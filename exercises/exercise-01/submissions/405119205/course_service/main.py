"""Course Service (port 8002).

Responsibilities:
- List available courses and course details.
- Let authenticated students select / view / remove courses.
- Authenticate callers by forwarding the Bearer token to the User
  Service over HTTP (``GET {USER_SERVICE_URL}/auth/verify``, 3 s timeout).

Run:
    .venv\\Scripts\\python.exe -m uvicorn course_service.main:app --port 8002
"""

from datetime import datetime, timezone

from fastapi import Depends, FastAPI, HTTPException, Request, Response, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from scalar_fastapi import add_scalar_reference

from .database import (
    create_db_engine,
    create_session_factory,
    get_database_url,
    init_db,
    seed_database,
)
from .models import Course, CourseSelection
from .schemas import CourseResponse, CourseSelectionResponse
from .user_client import InvalidToken, UserServiceUnavailable, verify_token

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user_id(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> int:
    """Validate the Bearer token via the User Service; return user_id."""
    if credentials is None or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    try:
        return verify_token(credentials.credentials)
    except InvalidToken:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except UserServiceUnavailable:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="User Service unavailable",
        )


def create_app(database_url: str | None = None) -> FastAPI:
    engine = create_db_engine(database_url or get_database_url())
    session_factory = create_session_factory(engine)

    # Initialize database + seed sample data at service startup.
    init_db(engine)
    with session_factory() as session:
        seed_database(session)

    # Scalar API documentation at /docs; default Swagger UI + ReDoc disabled.
    app = FastAPI(
        title="Course Service",
        version="1.0.0",
        docs_url=None,
        redoc_url=None,
        openapi_url="/openapi.json",
    )
    app.state.engine = engine
    app.state.session_factory = session_factory
    add_scalar_reference(
        app,
        route="/docs",
        authentication={"preferredSecurityScheme": "HTTPBearer"},
    )

    def get_db(request: Request):
        db: Session = request.app.state.session_factory()
        try:
            yield db
        finally:
            db.close()

    @app.get("/health", tags=["health"])
    def health() -> dict:
        return {"status": "ok"}

    # ---------------- Courses (all require authentication) ----------------

    @app.get("/courses", response_model=list[CourseResponse], tags=["courses"])
    def list_courses(
        user_id: int = Depends(get_current_user_id),
        db: Session = Depends(get_db),
    ) -> list[Course]:
        return list(db.execute(select(Course).order_by(Course.id)).scalars().all())

    @app.get(
        "/courses/{course_id}",
        response_model=CourseResponse,
        tags=["courses"],
    )
    def get_course(
        course_id: int,
        user_id: int = Depends(get_current_user_id),
        db: Session = Depends(get_db),
    ) -> Course:
        course = db.get(Course, course_id)
        if course is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Course not found"
            )
        return course

    # ---------------- My courses (all require authentication) ----------------

    @app.post(
        "/my-courses/{course_id}",
        response_model=CourseSelectionResponse,
        status_code=status.HTTP_201_CREATED,
        tags=["my-courses"],
    )
    def select_course(
        course_id: int,
        user_id: int = Depends(get_current_user_id),
        db: Session = Depends(get_db),
    ) -> CourseSelection:
        course = db.get(Course, course_id)
        if course is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Course not found"
            )

        already_selected = db.execute(
            select(CourseSelection).where(
                CourseSelection.user_id == user_id,
                CourseSelection.course_id == course_id,
            )
        ).scalar_one_or_none()
        if already_selected is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Course already selected",
            )

        selection = CourseSelection(
            user_id=user_id,
            course_id=course_id,
            selected_at=datetime.now(timezone.utc),
        )
        db.add(selection)
        try:
            db.commit()
        except IntegrityError:
            # Safety net: database uniqueness on (user_id, course_id).
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Course already selected",
            )
        db.refresh(selection)
        return selection

    @app.get(
        "/my-courses", response_model=list[CourseResponse], tags=["my-courses"]
    )
    def list_my_courses(
        user_id: int = Depends(get_current_user_id),
        db: Session = Depends(get_db),
    ) -> list[Course]:
        stmt = (
            select(Course)
            .join(CourseSelection, CourseSelection.course_id == Course.id)
            .where(CourseSelection.user_id == user_id)
            .order_by(CourseSelection.selected_at)
        )
        return list(db.execute(stmt).scalars().all())

    @app.delete(
        "/my-courses/{course_id}",
        status_code=status.HTTP_204_NO_CONTENT,
        tags=["my-courses"],
    )
    def remove_my_course(
        course_id: int,
        user_id: int = Depends(get_current_user_id),
        db: Session = Depends(get_db),
    ) -> Response:
        # Filter by BOTH user_id and course_id: a student can only
        # remove their own selection.
        selection = db.execute(
            select(CourseSelection).where(
                CourseSelection.user_id == user_id,
                CourseSelection.course_id == course_id,
            )
        ).scalar_one_or_none()
        if selection is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Selection not found",
            )
        db.delete(selection)
        db.commit()
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    return app


app = create_app()
