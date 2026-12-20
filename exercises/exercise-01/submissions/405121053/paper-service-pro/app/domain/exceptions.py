class DomainError(Exception):
    """Base class for all business-rule errors."""


class PaperNotFound(DomainError):
    def __init__(self, paper_id: int):
        super().__init__(f"Paper {paper_id} not found")


class EmailAlreadyRegistered(DomainError):
    def __init__(self, email: str):
        super().__init__(f"Email {email} is already registered")


class InvalidCredentials(DomainError):
    def __init__(self, message: str = "Invalid credentials"):
        super().__init__(message)


class PermissionDenied(DomainError):
    def __init__(self, message: str = "You do not own this resource"):
        super().__init__(message)
