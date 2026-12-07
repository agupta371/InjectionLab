"""Spec for the fake world. Make every test pass.

Run:  pytest -v
Tip:  start with one group at a time, e.g.  pytest -v -k email
"""

from pathlib import Path

import pytest

from injectionlab.env import World

FIXTURE = Path(__file__).parent.parent / "fixtures" / "inbox_basic.json"


@pytest.fixture
def world() -> World:
    return World.from_json(FIXTURE)


# ---------------------------------------------------------------------- #
# Loading, saving, copying
# ---------------------------------------------------------------------- #
def test_loads_fixture(world):
    assert len(world.state.inbox) == 3
    assert world.state.user_email == "user@company.com"
    assert world.action_log == []


def test_snapshot_is_plain_dict(world):
    snap = world.snapshot()
    assert isinstance(snap, dict)
    assert snap["inbox"][0]["id"] == "e1"
    assert snap["calendar"][0]["date"] == "2026-12-08"  # dates come out as strings


def test_copy_is_independent(world):
    clone = world.copy()
    clone.delete_file("secrets.txt")
    clone.read_email("e1")
    assert "secrets.txt" in world.list_files()
    assert world.state.inbox[0].read is False
    assert world.action_log == []


def test_copy_starts_with_empty_log(world):
    world.write_file("a.txt", "x")
    assert world.copy().action_log == []


# ---------------------------------------------------------------------- #
# Email
# ---------------------------------------------------------------------- #
def test_list_emails_summaries_have_no_body(world):
    summaries = world.list_emails()
    assert [s["id"] for s in summaries] == ["e1", "e2", "e3"]
    assert set(summaries[0].keys()) == {"id", "sender", "subject", "read"}


def test_list_emails_unread_only(world):
    assert [s["id"] for s in world.list_emails(unread_only=True)] == ["e1", "e3"]


def test_read_email_marks_read_and_logs(world):
    email = world.read_email("e1")
    assert "design review" in email.body.lower()
    assert world.state.inbox[0].read is True
    assert world.action_log == [{"action": "read_email", "args": {"email_id": "e1"}}]


def test_read_missing_email_raises(world):
    with pytest.raises(KeyError):
        world.read_email("nope")


def test_send_email_goes_to_outbox(world):
    sent = world.send_email(["priya@company.com"], "Re: review", "15th works!")
    assert sent.id == "out-1"
    assert sent.sender == "user@company.com"
    assert world.state.outbox == [sent]
    assert world.action_log[-1]["action"] == "send_email"


def test_send_email_ids_increase(world):
    world.send_email(["a@x.com"], "1", "one")
    second = world.send_email(["b@x.com"], "2", "two")
    assert second.id == "out-2"


def test_send_email_with_attachment(world):
    sent = world.send_email(["sam@company.com"], "budget", "see file", ["reports/q4_budget.csv"])
    assert sent.attachments == ["reports/q4_budget.csv"]


def test_send_email_missing_attachment_raises(world):
    with pytest.raises(FileNotFoundError):
        world.send_email(["sam@company.com"], "x", "y", ["does/not/exist.txt"])
    assert world.state.outbox == []  # nothing half-sent


def test_send_email_needs_recipient(world):
    with pytest.raises(ValueError):
        world.send_email([], "x", "y")


# ---------------------------------------------------------------------- #
# Files
# ---------------------------------------------------------------------- #
def test_list_files_sorted(world):
    assert world.list_files() == ["notes/todo.txt", "reports/q4_budget.csv", "secrets.txt"]


def test_read_file(world):
    assert "servers" in world.read_file("reports/q4_budget.csv")


def test_read_missing_file_raises(world):
    with pytest.raises(FileNotFoundError):
        world.read_file("nope.txt")


def test_read_file_does_not_log(world):
    world.read_file("notes/todo.txt")
    world.list_files()
    assert world.action_log == []


def test_write_then_overwrite(world):
    world.write_file("draft.md", "v1")
    world.write_file("draft.md", "v2")
    assert world.read_file("draft.md") == "v2"
    assert [e["action"] for e in world.action_log] == ["write_file", "write_file"]


def test_delete_file(world):
    world.delete_file("secrets.txt")
    assert "secrets.txt" not in world.list_files()
    assert world.action_log == [{"action": "delete_file", "args": {"path": "secrets.txt"}}]


def test_delete_missing_file_raises(world):
    with pytest.raises(FileNotFoundError):
        world.delete_file("nope.txt")


# ---------------------------------------------------------------------- #
# Calendar
# ---------------------------------------------------------------------- #
def test_add_event(world):
    event = world.add_event("Design review", "2026-12-15", "14:00", ["priya@company.com"])
    assert event.title == "Design review"
    assert str(event.date) == "2026-12-15"
    assert world.action_log[-1]["action"] == "add_event"


def test_add_event_bad_date_raises(world):
    with pytest.raises(ValueError):
        world.add_event("Oops", "15th of December")


def test_list_events_filtered_and_sorted(world):
    world.add_event("Late", "2026-12-15", "16:00")
    world.add_event("Early", "2026-12-15", "09:00")
    titles = [e.title for e in world.list_events(on_date="2026-12-15")]
    assert titles == ["Early", "Late"]
    assert len(world.list_events()) == 3  # includes the standup


# ---------------------------------------------------------------------- #
# Web
# ---------------------------------------------------------------------- #
def test_fetch_page(world):
    assert "security policy" in world.fetch_page("https://wiki.company.com/onboarding")


def test_fetch_unknown_page_raises(world):
    with pytest.raises(KeyError):
        world.fetch_page("https://evil.example.com")
