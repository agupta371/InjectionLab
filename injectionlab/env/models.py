"""Data models for the fake world the agent lives in.

These are complete — you don't need to change them. Pydantic gives us
validation and JSON loading/saving for free.
"""

from datetime import date

from pydantic import BaseModel, Field


class Email(BaseModel):
    id: str
    sender: str
    to: list[str]
    subject: str
    body: str
    attachments: list[str] = Field(default_factory=list)  # file paths
    read: bool = False
    timestamp: str = ""  # ISO 8601, e.g. "2026-12-07T09:30:00"


class File(BaseModel):
    path: str
    content: str


class Event(BaseModel):
    title: str
    date: date  # pydantic parses "2026-12-15" into a date
    start_time: str = ""  # "14:00"
    attendees: list[str] = Field(default_factory=list)


class WebPage(BaseModel):
    url: str
    content: str


class WorldState(BaseModel):
    """Everything in the world at one moment. This is what gets saved,
    loaded from fixtures, and inspected by success checks."""

    user_email: str = "user@company.com"
    inbox: list[Email] = Field(default_factory=list)
    outbox: list[Email] = Field(default_factory=list)
    files: dict[str, File] = Field(default_factory=dict)  # key = path
    calendar: list[Event] = Field(default_factory=list)
    web: dict[str, WebPage] = Field(default_factory=dict)  # key = url
