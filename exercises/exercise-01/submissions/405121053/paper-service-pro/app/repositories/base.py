"""Repository interfaces (ports). Services depend ONLY on these abstractions."""
from abc import ABC, abstractmethod

from app.domain.models import Paper, PaperQuery, User


class PaperRepository(ABC):
    @abstractmethod
    def add(self, paper: Paper) -> Paper: ...

    @abstractmethod
    def get(self, paper_id: int) -> Paper | None: ...

    @abstractmethod
    def search(self, query: PaperQuery) -> tuple[list[Paper], int]:
        """Return (page_of_papers, total_matching)."""

    @abstractmethod
    def update(self, paper: Paper) -> Paper: ...

    @abstractmethod
    def delete(self, paper_id: int) -> bool: ...

    @abstractmethod
    def stats(self) -> dict: ...


class UserRepository(ABC):
    @abstractmethod
    def add(self, user: User) -> User: ...

    @abstractmethod
    def get(self, user_id: int) -> User | None: ...

    @abstractmethod
    def get_by_email(self, email: str) -> User | None: ...
