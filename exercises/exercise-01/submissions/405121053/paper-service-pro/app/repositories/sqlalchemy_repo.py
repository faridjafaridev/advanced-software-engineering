"""SQLAlchemy implementation (adapter) of the repository ports."""
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.db.models import (
    AuthorORM,
    PaperAuthorORM,
    PaperORM,
    TagORM,
    UserORM,
    paper_tags,
)
from app.domain.models import Paper, PaperQuery, User
from app.repositories.base import PaperRepository, UserRepository

_SORT_COLUMNS = {
    "year": PaperORM.year,
    "title": PaperORM.title,
    "created_at": PaperORM.created_at,
}


def _to_domain(orm: PaperORM) -> Paper:
    return Paper(
        id=orm.id,
        title=orm.title,
        abstract=orm.abstract,
        year=orm.year,
        authors=[link.author.name for link in orm.author_links],
        tags=sorted(t.name for t in orm.tags),
        owner_id=orm.owner_id,
        created_at=orm.created_at,
    )


class SqlAlchemyPaperRepository(PaperRepository):
    def __init__(self, session: Session) -> None:
        self._s = session

    # ---- helpers -------------------------------------------------------
    def _get_or_create(self, model, name: str):
        obj = self._s.scalar(select(model).where(model.name == name))
        if obj is None:
            obj = model(name=name)
            self._s.add(obj)
            self._s.flush()
        return obj

    def _apply(self, orm: PaperORM, paper: Paper) -> None:
        orm.title, orm.abstract, orm.year = paper.title, paper.abstract, paper.year
        if orm.id is not None:  # replacing links: delete old rows first to avoid PK clashes
            orm.author_links.clear()
            self._s.flush()
        orm.author_links = [
            PaperAuthorORM(author=self._get_or_create(AuthorORM, name), position=i)
            for i, name in enumerate(paper.authors)
        ]
        orm.tags = [self._get_or_create(TagORM, name) for name in paper.tags]

    # ---- port implementation -------------------------------------------
    def add(self, paper: Paper) -> Paper:
        orm = PaperORM(owner_id=paper.owner_id)
        self._apply(orm, paper)
        self._s.add(orm)
        self._s.commit()
        return _to_domain(orm)

    def get(self, paper_id: int) -> Paper | None:
        orm = self._s.get(PaperORM, paper_id)
        return _to_domain(orm) if orm else None

    def search(self, query: PaperQuery) -> tuple[list[Paper], int]:
        stmt = select(PaperORM)
        if query.q:
            like = f"%{query.q}%"
            stmt = stmt.where(or_(PaperORM.title.ilike(like), PaperORM.abstract.ilike(like)))
        if query.year is not None:
            stmt = stmt.where(PaperORM.year == query.year)
        if query.tag:
            stmt = stmt.where(PaperORM.tags.any(TagORM.name == query.tag.lower()))

        total = self._s.scalar(select(func.count()).select_from(stmt.subquery())) or 0

        column = _SORT_COLUMNS.get(query.sort_by, PaperORM.created_at)
        ordering = column.desc() if query.order == "desc" else column.asc()
        stmt = stmt.order_by(ordering, PaperORM.id).limit(query.limit).offset(query.offset)
        return [_to_domain(o) for o in self._s.scalars(stmt).all()], total

    def update(self, paper: Paper) -> Paper:
        orm = self._s.get(PaperORM, paper.id)
        self._apply(orm, paper)
        self._s.commit()
        return _to_domain(orm)

    def delete(self, paper_id: int) -> bool:
        orm = self._s.get(PaperORM, paper_id)
        if orm is None:
            return False
        self._s.delete(orm)
        self._s.commit()
        return True

    def stats(self) -> dict:
        s = self._s
        total = s.scalar(select(func.count(PaperORM.id))) or 0
        per_year = {
            year: n
            for year, n in s.execute(
                select(PaperORM.year, func.count()).group_by(PaperORM.year).order_by(PaperORM.year)
            )
        }
        tag_count = func.count(paper_tags.c.paper_id)
        top_tags = [
            {"tag": name, "count": n}
            for name, n in s.execute(
                select(TagORM.name, tag_count)
                .join(paper_tags, paper_tags.c.tag_id == TagORM.id)
                .group_by(TagORM.id, TagORM.name)
                .order_by(tag_count.desc(), TagORM.name)
                .limit(5)
            )
        ]
        author_count = func.count(PaperAuthorORM.paper_id)
        top_authors = [
            {"author": name, "papers": n}
            for name, n in s.execute(
                select(AuthorORM.name, author_count)
                .join(PaperAuthorORM, PaperAuthorORM.author_id == AuthorORM.id)
                .group_by(AuthorORM.id, AuthorORM.name)
                .order_by(author_count.desc(), AuthorORM.name)
                .limit(5)
            )
        ]
        return {
            "total": total,
            "per_year": per_year,
            "top_tags": top_tags,
            "top_authors": top_authors,
        }


class SqlAlchemyUserRepository(UserRepository):
    def __init__(self, session: Session) -> None:
        self._s = session

    @staticmethod
    def _to_domain(orm: UserORM) -> User:
        return User(id=orm.id, email=orm.email, hashed_password=orm.hashed_password)

    def add(self, user: User) -> User:
        orm = UserORM(email=user.email, hashed_password=user.hashed_password)
        self._s.add(orm)
        self._s.commit()
        return self._to_domain(orm)

    def get(self, user_id: int) -> User | None:
        orm = self._s.get(UserORM, user_id)
        return self._to_domain(orm) if orm else None

    def get_by_email(self, email: str) -> User | None:
        orm = self._s.scalar(select(UserORM).where(UserORM.email == email))
        return self._to_domain(orm) if orm else None
