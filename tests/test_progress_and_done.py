"""S2: retro progress bar, plus marking todos as done (moved here from S4)."""

import pytest
from django.contrib.staticfiles import finders

from entries.models import Entry

pytestmark = pytest.mark.django_db


def count_blocks(html):
    return html.count('class="progress__block"')


@pytest.mark.parametrize(
    "done, still_open, percent, blocks",
    [
        (0, 0, 0, 0),  # no todos at all: empty bar
        (0, 3, 0, 0),
        (1, 1, 50, 10),
        (1, 2, 33, 6),  # rounded down
        (39, 1, 97, 19),  # almost done is not shown as full
        (2, 0, 100, 20),
    ],
)
def test_progress_bar_matches_done_todos(client, done, still_open, percent, blocks):
    for _ in range(done):
        Entry.objects.create(title="done", done=True)
    for _ in range(still_open):
        Entry.objects.create(title="open")

    html = client.get("/").content.decode()

    assert f"{done} of {done + still_open} done" in html
    assert f'aria-valuenow="{percent}"' in html
    assert count_blocks(html) == blocks


def test_notes_do_not_count_for_progress(client):
    Entry.objects.create(title="A todo", done=True)
    Entry.objects.create(title="A note", kind="note")

    html = client.get("/").content.decode()

    assert "1 of 1 done" in html
    assert count_blocks(html) == 20


def test_toggle_marks_todo_done_and_open_again(client):
    todo = Entry.objects.create(title="Buy milk")
    url = f"/entries/{todo.pk}/toggle/"

    html = client.post(url, follow=True).content.decode()
    todo.refresh_from_db()
    assert todo.done
    assert "entry--done" in html
    assert "DONE" in html

    html = client.post(url, follow=True).content.decode()
    todo.refresh_from_db()
    assert not todo.done
    assert "entry--done" not in html


def test_toggle_only_works_with_post(client):
    todo = Entry.objects.create(title="Buy milk")

    response = client.get(f"/entries/{todo.pk}/toggle/")

    assert response.status_code == 405
    todo.refresh_from_db()
    assert not todo.done


def test_notes_have_no_checkbox_and_cannot_be_done(client):
    note = Entry.objects.create(title="ideas", body="paint the door", kind="note")

    html = client.get("/").content.decode()
    response = client.post(f"/entries/{note.pk}/toggle/")

    assert "ideas.txt" in html
    assert "paint the door" in html
    assert 'class="entry__check"' not in html
    assert response.status_code == 404


def test_page_uses_local_files_and_nothing_online(client):
    html = client.get("/").content.decode()

    assert "http" not in html
    for name in ["entries/style.css", "entries/windows.js"]:
        assert f"/static/{name}" in html
        with open(finders.find(name), encoding="utf-8") as static_file:
            assert "http" not in static_file.read()
