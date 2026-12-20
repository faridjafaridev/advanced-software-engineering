from typing import Literal

from fastapi import APIRouter, Depends, Query, Response, status

from app.api.deps import get_current_user, get_paper_service
from app.api.schemas import PaperCreate, PaperOut, PaperPage, PaperUpdate
from app.domain.models import PaperQuery, User
from app.services.paper_service import PaperService

router = APIRouter(prefix="/api/v1/papers", tags=["papers"])


@router.get("", response_model=PaperPage)
def list_papers(
    q: str | None = Query(None, description="Search in title and abstract"),
    tag: str | None = None,
    year: int | None = None,
    sort_by: Literal["year", "title", "created_at"] = "created_at",
    order: Literal["asc", "desc"] = "desc",
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    svc: PaperService = Depends(get_paper_service),
):
    query = PaperQuery(q=q, tag=tag, year=year, sort_by=sort_by, order=order,
                       limit=limit, offset=offset)
    papers, total = svc.search(query)
    return PaperPage(
        items=[PaperOut.model_validate(p) for p in papers],
        total=total, limit=limit, offset=offset,
    )


@router.get("/stats")
def stats(svc: PaperService = Depends(get_paper_service)):
    return svc.stats()


@router.get("/{paper_id}", response_model=PaperOut)
def get_paper(paper_id: int, svc: PaperService = Depends(get_paper_service)):
    return PaperOut.model_validate(svc.get(paper_id))


@router.post("", response_model=PaperOut, status_code=status.HTTP_201_CREATED)
def create_paper(
    body: PaperCreate,
    user: User = Depends(get_current_user),
    svc: PaperService = Depends(get_paper_service),
):
    return PaperOut.model_validate(svc.create(owner_id=user.id, **body.model_dump()))


@router.patch("/{paper_id}", response_model=PaperOut)
def update_paper(
    paper_id: int,
    body: PaperUpdate,
    user: User = Depends(get_current_user),
    svc: PaperService = Depends(get_paper_service),
):
    changes = {k: v for k, v in body.model_dump(exclude_unset=True).items() if v is not None}
    return PaperOut.model_validate(svc.update(paper_id, user.id, changes))


@router.delete("/{paper_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_paper(
    paper_id: int,
    user: User = Depends(get_current_user),
    svc: PaperService = Depends(get_paper_service),
):
    svc.delete(paper_id, user.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
