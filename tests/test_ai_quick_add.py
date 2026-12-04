"""A1: AI quick add. The Claude API is replaced by fakes; no test calls the real API."""

import os
from datetime import datetime
from types import SimpleNamespace

import pytest
from django.utils import timezone

from ai import llm
from entries.models import Entry

pytestmark = pytest.mark.django_db


@pytest.fixture
def ai_on(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")


@pytest.fixture
def ai_off(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)


@pytest.fixture
def fake_ai(monkeypatch, ai_on):
    """Pretend Claude understood 'shopping tomorrow at 4 p.m.'."""
    calls = []

    def fake_parse(text, now):
        calls.append((text, now))
        return [
            llm.Proposal(
                kind="todo", title="Shopping", due_at=datetime(2026, 12, 5, 16, 0), body=""
            )
        ]

    monkeypatch.setattr(llm, "parse_entries", fake_parse)
    return calls


# --- The button only shows when AI is set up ---------------------------------


def test_smart_add_button_hidden_without_api_key(client, ai_off):
    html = client.get("/").content.decode()

    assert "Smart add" not in html
    assert "Add" in html  # normal adding still works


def test_smart_add_button_shown_with_api_key(client, ai_on):
    assert "Smart add" in client.get("/").content.decode()


# --- AI proposes, user decides -------------------------------------------------


def test_smart_add_shows_proposal_and_saves_nothing(client, fake_ai):
    response = client.post("/smart-add/", {"title": "I have to go shopping tomorrow at 4 p.m."})

    html = response.content.decode()
    assert response.status_code == 200
    assert "AI suggestion" in html
    assert 'value="Shopping"' in html
    assert 'value="2026-12-05T16:00"' in html
    assert "I have to go shopping tomorrow at 4 p.m." in html  # original text is shown
    assert Entry.objects.count() == 0  # nothing saved before the user confirms


def test_smart_add_sends_current_local_time(client, fake_ai):
    client.post("/smart-add/", {"title": "call mom at 9"})

    text, now = fake_ai[0]
    assert text == "call mom at 9"
    assert abs(now - timezone.localtime().replace(tzinfo=None)).total_seconds() < 60


def test_saving_the_proposal_creates_the_entry(client, ai_on):
    response = client.post(
        "/smart-add/save/",
        {"kind": "todo", "title": "Shopping", "due_at": "2026-12-05T16:00", "body": ""},
    )

    assert response.status_code == 302
    todo = Entry.objects.get()
    assert todo.title == "Shopping"
    local_due = timezone.localtime(todo.due_at)
    assert (local_due.day, local_due.hour) == (5, 16)


def test_user_can_change_the_proposal_before_saving(client, ai_on):
    client.post("/smart-add/save/", {"kind": "note", "title": "Changed my mind", "due_at": "2026-12-05T16:00"})

    note = Entry.objects.get()
    assert note.kind == Entry.Kind.NOTE
    assert note.title == "Changed my mind"
    assert note.due_at is None  # notes never keep a due date


def test_invalid_proposal_is_shown_again_with_error(client, ai_on):
    response = client.post(
        "/smart-add/save/", {"kind": "todo", "title": "  ", "original": "my text"}
    )

    html = response.content.decode()
    assert "Please type something to add." in html
    assert "my text" in html
    assert Entry.objects.count() == 0


# --- Errors never lose what the user typed ------------------------------------


def test_ai_error_shows_message_and_keeps_text(client, ai_on, monkeypatch):
    def broken(text, now):
        raise llm.AIError("Could not reach the AI. Check your internet connection.")

    monkeypatch.setattr(llm, "parse_entries", broken)

    response = client.post("/smart-add/", {"title": "dentist friday 10am"})

    html = response.content.decode()
    assert "Could not reach the AI" in html
    assert 'value="dentist friday 10am"' in html
    assert Entry.objects.count() == 0


def test_smart_add_with_empty_text_shows_error(client, fake_ai):
    response = client.post("/smart-add/", {"title": "   "}, follow=True)

    assert "Type something first" in response.content.decode()
    assert fake_ai == []  # the AI was not called


def test_smart_add_only_accepts_post(client, ai_on):
    assert client.get("/smart-add/").status_code == 405


# --- The llm module itself -----------------------------------------------------


def test_parse_without_key_raises(ai_off):
    with pytest.raises(llm.AIError):
        llm.parse_entries("anything", datetime(2026, 12, 4, 14, 30))


def _fake_client(*items, stop_reason="end_turn"):
    """A stand-in for anthropic.Anthropic() that returns the given entries."""
    output = llm._EntriesOutput(entries=list(items)) if stop_reason != "refusal" else None
    response = SimpleNamespace(parsed_output=output, stop_reason=stop_reason)
    return SimpleNamespace(messages=SimpleNamespace(parse=lambda **kwargs: response))


def test_parse_converts_claude_output(ai_on):
    output = llm._QuickAddOutput(
        kind="todo", title=" Go shopping ", due_at="2026-12-05T16:00", details=""
    )

    proposals = llm.parse_entries("x", datetime(2026, 12, 4, 14, 30), client=_fake_client(output))

    assert proposals == [llm.Proposal("todo", "Go shopping", datetime(2026, 12, 5, 16, 0), "")]


def test_bad_date_from_claude_is_ignored(ai_on):
    output = llm._QuickAddOutput(kind="todo", title="X", due_at="tomorrow-ish", details="")

    [proposal] = llm.parse_entries("x", datetime(2026, 12, 4), client=_fake_client(output))

    assert proposal.due_at is None


def test_notes_never_get_a_due_date(ai_on):
    output = llm._QuickAddOutput(kind="note", title="Idea", due_at="2026-12-05T16:00", details="")

    [proposal] = llm.parse_entries("x", datetime(2026, 12, 4), client=_fake_client(output))

    assert proposal.due_at is None


def test_refusal_raises_friendly_error(ai_on):
    with pytest.raises(llm.AIError):
        llm.parse_entries("x", datetime(2026, 12, 4), client=_fake_client(stop_reason="refusal"))


# --- Optional: one real call, only when asked for -----------------------------


@pytest.mark.skipif(
    os.getenv("RUN_LIVE_AI") != "1", reason="set RUN_LIVE_AI=1 to call the real Claude API"
)
def test_live_claude_understands_the_handout_example():
    [proposal] = llm.parse_entries(
        "I have to go shopping tomorrow at 4 p.m.", datetime(2026, 12, 4, 14, 30)
    )

    assert proposal.kind == "todo"
    assert "shop" in proposal.title.lower()
    assert proposal.due_at == datetime(2026, 12, 5, 16, 0)
