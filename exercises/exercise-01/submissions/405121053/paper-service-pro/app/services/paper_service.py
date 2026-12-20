"""Service layer: business rules (normalisation, ownership). Knows nothing about HTTP/SQL."""
from app.domain.exceptions import PaperNotFound, PermissionDenied
from app.domain.models import Paper, PaperQuery
from app.repositories.base import PaperRepository


def _dedupe(names: list[str], lower: bool = False) -> list[str]:
    """Strip, drop empties, remove case-insensitive duplicates while keeping order."""
    seen, out = set(), []
    for raw in names:
        name = raw.strip()
        name = name.lower() if lower else name
        if name and name.lower() not in seen:
            seen.add(name.lower())
            out.append(name)
    return out


class PaperService:
    def __init__(self, repo: PaperRepository) -> None:
        self._repo = repo

    def create(
        self,
        owner_id: int,
        title: str,
        year: int,
        authors: list[str],
        tags: list[str] | None = None,
        abstract: str = "",
    ) -> Paper:
        paper = Paper(
            title=title.strip(),
            year=year,
            authors=_dedupe(authors),
            tags=_dedupe(tags or [], lower=True),
            abstract=abstract,
            owner_id=owner_id,
        )
        return self._repo.add(paper)

    def get(self, paper_id: int) -> Paper:
        paper = self._repo.get(paper_id)
        if paper is None:
            raise PaperNotFound(paper_id)
        return paper

    def search(self, query: PaperQuery) -> tuple[list[Paper], int]:
        return self._repo.search(query)

    def _get_owned(self, paper_id: int, user_id: int) -> Paper:
        paper = self.get(paper_id)
        if paper.owner_id != user_id:
            raise PermissionDenied()
        return paper

    def update(self, paper_id: int, user_id: int, changes: dict) -> Paper:
        paper = self._get_owned(paper_id, user_id)
        if "authors" in changes:
            changes["authors"] = _dedupe(changes["authors"])
        if "tags" in changes:
            changes["tags"] = _dedupe(changes["tags"], lower=True)
        for key, value in changes.items():
            setattr(paper, key, value)
        return self._repo.update(paper)

    def delete(self, paper_id: int, user_id: int) -> None:
        self._get_owned(paper_id, user_id)
        self._repo.delete(paper_id)

    def stats(self) -> dict:
        return self._repo.stats()
