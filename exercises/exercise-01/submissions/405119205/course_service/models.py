"""Database models for the Course Service."""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class Course(Base):
    __tablename__ = "courses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    course_code: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    instructor: Mapped[str] = mapped_column(String(120), nullable=False)
    credits: Mapped[int] = mapped_column(Integer, nullable=False)


class CourseSelection(Base):
    """Association table (many-to-many). NOT a business entity.

    ``user_id`` references a user in the User Service. It is NOT a
    foreign key to another database. ``course_id`` IS a foreign key to
    the ``courses`` table in this same database.
    """

    __tablename__ = "course_selections"
    __table_args__ = (
        UniqueConstraint("user_id", "course_id", name="uq_user_course_selection"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    course_id: Mapped[int] = mapped_column(
        ForeignKey("courses.id"), nullable=False, index=True
    )
    selected_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
