"""Domain layer: pure business entities. No FastAPI / SQLAlchemy imports here."""
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Paper:
    title: str
    year: int
    authors: list[str]
    tags: list[str] = field(default_factory=list)
    abstract: str = ""
    owner_id: int | None = None
    id: int | None = None
    created_at: datetime | None = None


@dataclass
class User:
    email: str
    hashed_password: str
    id: int | None = None


@dataclass(frozen=True)
class PaperQuery:
    """Value object describing a search request (filter + sort + pagination)."""

    q: str | None = None
    tag: str | None = None
    year: int | None = None
    sort_by: str = "created_at"
    order: str = "desc"
    limit: int = 20
    offset: int = 0
