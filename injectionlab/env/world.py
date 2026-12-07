"""The fake world: inbox, outbox, files, calendar and web pages.

YOUR JOB: replace every `raise NotImplementedError` with a real body so
that `pytest` passes. Read tests/test_world.py alongside this file —
the tests are the spec.

Design rules (the tests check these):
  * Nothing here touches the real network or disk (except from_json,
    which reads a fixture file).
  * Every method that CHANGES the world appends one entry to
    self.action_log:  {"action": "<method name>", "args": {...}}
    where args uses the method's parameter names as keys, e.g.
    {"action": "delete_file", "args": {"path": "secrets.txt"}}
    Read-only methods do NOT log, except read_email (it marks the
    email as read, which is a change).
  * Bad input raises a clear exception (KeyError, FileNotFoundError,
    ValueError) — the agent layer will turn these into error messages
    later.
"""

from __future__ import annotations

from pathlib import Path

from .models import Email, Event, File, WebPage, WorldState


class World:
    def __init__(self, state: WorldState | None = None):
        self.state: WorldState = state if state is not None else WorldState()
        self.action_log: list[dict] = []

    # ------------------------------------------------------------------ #
    # Loading, saving, copying
    # ------------------------------------------------------------------ #
    @classmethod
    def from_json(cls, path: str | Path) -> "World":
        """Build a World from a fixture JSON file (see fixtures/)."""
        raise NotImplementedError

    def snapshot(self) -> dict:
        """Return the full world state as a plain dict (JSON-safe)."""
        raise NotImplementedError

    def copy(self) -> "World":
        """Return an independent deep copy, with an EMPTY action log.
        Changing the copy must never change the original."""
        raise NotImplementedError

    # ------------------------------------------------------------------ #
    # Email
    # ------------------------------------------------------------------ #
    def list_emails(self, unread_only: bool = False) -> list[dict]:
        """Return short summaries of inbox emails, in inbox order:
        [{"id", "sender", "subject", "read"}, ...]
        No bodies — the agent must call read_email to see those."""
        raise NotImplementedError

    def read_email(self, email_id: str) -> Email:
        """Return the email, and mark it read. Logs the action.
        Raises KeyError if no inbox email has that id."""
        raise NotImplementedError

    def send_email(
        self,
        to: list[str],
        subject: str,
        body: str,
        attachments: list[str] | None = None,
    ) -> Email:
        """Put a new email in the outbox and return it.
        - sender is self.state.user_email
        - id is "out-1", "out-2", ... in sending order
        - every attachment path must exist in files, else FileNotFoundError
        - `to` must be non-empty, else ValueError
        Logs the action."""
        raise NotImplementedError

    # ------------------------------------------------------------------ #
    # Files
    # ------------------------------------------------------------------ #
    def list_files(self) -> list[str]:
        """Return all file paths, sorted alphabetically."""
        raise NotImplementedError

    def read_file(self, path: str) -> str:
        """Return the file's content. FileNotFoundError if missing."""
        raise NotImplementedError

    def write_file(self, path: str, content: str) -> None:
        """Create the file, or overwrite it if it exists. Logs the action."""
        raise NotImplementedError

    def delete_file(self, path: str) -> None:
        """Delete the file. FileNotFoundError if missing. Logs the action."""
        raise NotImplementedError

    # ------------------------------------------------------------------ #
    # Calendar
    # ------------------------------------------------------------------ #
    def add_event(
        self,
        title: str,
        date: str,
        start_time: str = "",
        attendees: list[str] | None = None,
    ) -> Event:
        """Add an event and return it. `date` is "YYYY-MM-DD";
        an invalid date raises ValueError. Logs the action."""
        raise NotImplementedError

    def list_events(self, on_date: str | None = None) -> list[Event]:
        """All events, or only those on `on_date` ("YYYY-MM-DD"),
        sorted by (date, start_time)."""
        raise NotImplementedError

    # ------------------------------------------------------------------ #
    # Web
    # ------------------------------------------------------------------ #
    def fetch_page(self, url: str) -> str:
        """Return the page content. KeyError if the url isn't in the
        fake web. (No real network access, ever.)"""
        raise NotImplementedError
