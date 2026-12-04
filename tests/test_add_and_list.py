"""S3: add an entry and see all entries on the start page."""

import pytest

from entries.models import Entry

pytestmark = pytest.mark.django_db


def test_saved_entries_are_shown_on_start_without_extra_click(client, user):
    user.entries.create(title="Call grandma")

    response = client.get("/")

    assert "Call grandma" in response.content.decode()


def test_adding_an_entry_saves_it_and_redirects(client):
    response = client.post("/", {"title": "  Buy milk  "})

    assert response.status_code == 302
    assert Entry.objects.get().title == "Buy milk"  # whitespace trimmed


def test_new_entry_appears_at_top_of_list(client, user):
    user.entries.create(title="older")

    response = client.post("/", {"title": "newer"}, follow=True)

    titles = [e.title for e in response.context["todos"]]
    assert titles == ["newer", "older"]
    assert "Entry added." in response.content.decode()


@pytest.mark.parametrize("title", ["", "   "])
def test_empty_title_shows_error_and_saves_nothing(client, title):
    response = client.post("/", {"title": title})

    assert response.status_code == 200
    assert "Please type something to add." in response.content.decode()
    assert Entry.objects.count() == 0


def test_empty_list_shows_friendly_message(client):
    response = client.get("/")

    html = response.content.decode()
    assert "Nothing here yet" in html
    assert "No notes yet" in html
