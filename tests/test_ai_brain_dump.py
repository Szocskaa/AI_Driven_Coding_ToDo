"""A3: brain dump - one messy text becomes several proposed entries to tick and save.

The Claude API is faked; no test calls the real API.
"""

import os
from datetime import datetime
from types import SimpleNamespace

import pytest

from ai import llm
from entries.models import Entry

pytestmark = pytest.mark.django_db

DUMP = "dentist monday 10am, buy present for Anna, idea: pizza night"


@pytest.fixture
def fake_ai(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")

    def fake_parse(text, now):
        return [
            llm.Proposal("todo", "Dentist", datetime(2026, 12, 7, 10, 0), ""),
            llm.Proposal("todo", "Buy present for Anna", None, "before her birthday"),
            llm.Proposal("note", "Pizza night", None, ""),
        ]

    monkeypatch.setattr(llm, "parse_entries", fake_parse)


def dump_post(rows, original=DUMP):
    """Build the POST data the brain dump list sends."""
    data = {
        "dump-TOTAL_FORMS": str(len(rows)),
        "dump-INITIAL_FORMS": str(len(rows)),
        "original": original,
    }
    for i, row in enumerate(rows):
        for key, value in row.items():
            data[f"dump-{i}-{key}"] = value
    return data


ROWS = [
    {"include": "on", "kind": "todo", "title": "Dentist", "due_at": "2026-12-07T10:00", "body": ""},
    {"include": "on", "kind": "todo", "title": "Buy present for Anna", "due_at": "", "body": "before her birthday"},
    {"include": "on", "kind": "note", "title": "Pizza night", "due_at": "", "body": ""},
]


def test_several_items_show_a_list_with_all_ticked(client, fake_ai):
    response = client.post("/smart-add/", {"title": DUMP})

    html = response.content.decode()
    assert "AI found 3 entries" in html
    for title in ("Dentist", "Buy present for Anna", "Pizza night"):
        assert f'value="{title}"' in html
    assert html.count('name="dump-0-include"') == 1
    assert html.count("checked") >= 3  # every row ticked by default
    assert Entry.objects.count() == 0  # nothing saved yet


def test_saving_the_list_creates_all_ticked_entries(client):
    response = client.post("/smart-add/save-list/", dump_post(ROWS), follow=True)

    assert "3 entries added." in response.content.decode()
    assert Entry.objects.filter(kind="todo").count() == 2
    note = Entry.objects.get(kind="note")
    assert note.title == "Pizza night"
    assert Entry.objects.get(title="Buy present for Anna").body == "before her birthday"


def test_unticked_rows_are_not_saved(client):
    rows = [dict(ROWS[0]), dict(ROWS[1], include=""), dict(ROWS[2])]
    rows[1].pop("include")  # an unticked checkbox sends nothing

    client.post("/smart-add/save-list/", dump_post(rows))

    assert sorted(Entry.objects.values_list("title", flat=True)) == ["Dentist", "Pizza night"]


def test_unticked_row_may_be_left_invalid(client):
    rows = [dict(ROWS[0]), {"kind": "todo", "title": "", "due_at": "rubbish", "body": ""}]

    client.post("/smart-add/save-list/", dump_post(rows))

    assert list(Entry.objects.values_list("title", flat=True)) == ["Dentist"]


def test_edited_rows_are_saved_as_edited(client):
    rows = [dict(ROWS[0], title="Dentist (Dr. Kovács)", kind="note")]

    client.post("/smart-add/save-list/", dump_post(rows))

    entry = Entry.objects.get()
    assert entry.title == "Dentist (Dr. Kovács)"
    assert entry.kind == "note"
    assert entry.due_at is None  # became a note, so no due date


def test_nothing_ticked_shows_message_and_saves_nothing(client):
    rows = [{k: v for k, v in row.items() if k != "include"} for row in ROWS]

    response = client.post("/smart-add/save-list/", dump_post(rows))

    html = response.content.decode()
    assert "Nothing ticked" in html
    assert DUMP in html  # the list and the original text are still there
    assert Entry.objects.count() == 0


def test_invalid_ticked_row_keeps_the_list_and_saves_nothing(client):
    rows = [dict(ROWS[0]), dict(ROWS[1], title="   ")]

    response = client.post("/smart-add/save-list/", dump_post(rows))

    assert "Please type something to add." in response.content.decode()
    assert Entry.objects.count() == 0  # all or nothing


def test_broken_form_data_is_handled(client):
    response = client.post("/smart-add/save-list/", {"original": DUMP}, follow=True)

    assert "Something went wrong" in response.content.decode()
    assert Entry.objects.count() == 0


def test_long_text_is_accepted_by_the_assistant(client, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")

    html = client.get("/").content.decode()

    assert 'maxlength="1000"' in html


# --- The llm module: splitting ------------------------------------------------


def _fake_client(*items):
    output = llm._EntriesOutput(entries=list(items))
    response = SimpleNamespace(parsed_output=output, stop_reason="end_turn")
    return SimpleNamespace(messages=SimpleNamespace(parse=lambda **kwargs: response))


def _item(title, kind="todo", due_at="", details=""):
    return llm._QuickAddOutput(kind=kind, title=title, due_at=due_at, details=details)


def test_parse_returns_every_item(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    client = _fake_client(_item("A"), _item("B", kind="note"), _item("C"))

    proposals = llm.parse_entries("x", datetime(2026, 12, 4), client=client)

    assert [(p.title, p.kind) for p in proposals] == [("A", "todo"), ("B", "note"), ("C", "todo")]


def test_parse_keeps_at_most_ten_items(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    client = _fake_client(*[_item(f"item {i}") for i in range(15)])

    assert len(llm.parse_entries("x", datetime(2026, 12, 4), client=client)) == llm.MAX_ENTRIES


def test_parse_drops_empty_items_and_fails_if_nothing_left(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")

    proposals = llm.parse_entries("x", datetime(2026, 12, 4), client=_fake_client(_item(" "), _item("Real")))
    assert [p.title for p in proposals] == ["Real"]

    with pytest.raises(llm.AIError):
        llm.parse_entries("x", datetime(2026, 12, 4), client=_fake_client(_item("  ")))


@pytest.mark.skipif(
    os.getenv("RUN_LIVE_AI") != "1", reason="set RUN_LIVE_AI=1 to call the real Claude API"
)
def test_live_claude_splits_a_brain_dump():
    proposals = llm.parse_entries(
        "dentist on monday 10am, buy a present for Anna, and an idea for later: pizza night",
        datetime(2026, 12, 4, 14, 30),
    )

    assert len(proposals) == 3
    assert proposals[0].due_at == datetime(2026, 12, 7, 10, 0)
    assert proposals[2].kind == "note"
