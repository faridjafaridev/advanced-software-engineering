"""Unit tests of the service layer using a FAKE repository: no database, no HTTP.

This is the practical payoff of the Repository pattern / Dependency Inversion.
"""
import pytest

from app.domain.exceptions import PaperNotFound, PermissionDenied
from app.domain.models import Paper, PaperQuery
from app.repositories.base import PaperRepository
from app.services.paper_service import PaperService


class FakePaperRepository(PaperRepository):
    def __init__(self):
        self.data: dict[int, Paper] = {}

    def add(self, paper):
        paper.id = len(self.data) + 1
        self.data[paper.id] = paper
        return paper

    def get(self, paper_id):
        return self.data.get(paper_id)

    def search(self, query: PaperQuery):
        items = list(self.data.values())
        return items, len(items)

    def update(self, paper):
        self.data[paper.id] = paper
        return paper

    def delete(self, paper_id):
        return self.data.pop(paper_id, None) is not None

    def stats(self):
        return {"total": len(self.data)}


@pytest.fixture
def svc():
    return PaperService(FakePaperRepository())


def test_create_normalises(svc):
    p = svc.create(1, "  Title  ", 2024, ["A", "a", " B "], ["ML", "ml"])
    assert p.title == "Title" and p.authors == ["A", "B"] and p.tags == ["ml"]


def test_get_missing_raises(svc):
    with pytest.raises(PaperNotFound):
        svc.get(42)


def test_ownership_enforced(svc):
    p = svc.create(1, "Title", 2024, ["A"])
    with pytest.raises(PermissionDenied):
        svc.update(p.id, 2, {"year": 2000})
    with pytest.raises(PermissionDenied):
        svc.delete(p.id, 2)
    assert svc.update(p.id, 1, {"year": 2000}).year == 2000
