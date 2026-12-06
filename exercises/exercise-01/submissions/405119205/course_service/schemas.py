"""Pydantic schemas for the Course Service API."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class CourseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    course_code: str
    title: str
    instructor: str
    credits: int


class CourseSelectionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    course_id: int
    selected_at: datetime
