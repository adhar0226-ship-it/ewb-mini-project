from datetime import datetime

from pydantic import BaseModel, ConfigDict


class NoteIn(BaseModel):
    """Request payload for creating or updating a note."""

    title: str
    content: str


class NoteOut(BaseModel):
    """Response schema for a note."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    content: str


class Question(BaseModel):
    """Request payload for asking the local AI model."""

    question: str


class QAOut(BaseModel):
    """Response schema for a saved AI question and answer."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    question: str
    answer: str
    created_at: datetime
