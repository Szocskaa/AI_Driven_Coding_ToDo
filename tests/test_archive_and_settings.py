"""S10: done todos are archived after some days, and each user has their own settings."""

from datetime import timedelta
from importlib import import_module

import pytest
from django.apps import apps
from django.utils import timezone

from entries.models import Entry, UserSettings

pytestmark = pytest.mark.django_db

DEFAULTS = {"archive_days": 3, "trash_days": 30, "background": "day"}


def create_done(user, days_ago=0, **fields):
    """Create a todo that was marked as done some days ago."""
    done_at = timezone.now() - timedelta(days=days_ago)
    return user.entries.create(done=True, done_at=done_at, **fields)


def save_settings(client, **changes):
    """Press OK in settings.exe. Everything that is not in `changes` has its default value."""
    return client.post("/settings/", {**DEFAULTS, **changes}, follow=True)


# ---------- done_at ----------


def test_marking_a_todo_saves_the_date_and_unmarking_removes_it(client, user):
    todo = user.entries.create(title="Buy milk")
    assert todo.done_at is None

    client.post(f"/entries/{todo.pk}/toggle/")
    todo.refresh_from_db()
    assert timezone.now() - todo.done_at < timedelta(minutes=1)

    client.post(f"/entries/{todo.pk}/toggle/")
    todo.refresh_from_db()
    assert todo.done_at is None


def test_editing_a_done_todo_keeps_the_date(client, user):
    todo = create_done(user, days_ago=2, title="old")

    client.post(f"/entries/{todo.pk}/edit/", {"title": "new"})

    done_at = todo.done_at
    todo.refresh_from_db()
    assert (todo.title, todo.done_at) == ("new", done_at)


def test_migration_gives_old_done_todos_the_date_of_their_last_change(user):
    done = user.entries.create(title="done", done=True)
    still_open = user.entries.create(title="open")
    Entry.objects.update(done_at=None)  # like before the migration

    import_module("entries.migrations.0005_archive_and_settings").fill_done_at(apps, None)

    done.refresh_from_db()
    still_open.refresh_from_db()
    assert done.done_at == done.updated_at
    assert still_open.done_at is None


# ---------- Archive ----------


def test_done_todos_move_to_the_archive_after_3_days(client, user):
    create_done(user, days_ago=2, title="two days")
    create_done(user, days_ago=3, title="three days")

    home = client.get("/").content.decode()
    archive = client.get("/archive/").content.decode()

    assert "two days" in home and "two days" not in archive
    assert "three days" in archive and "three days" not in home
    assert "1 of 1 done" in home  # the archive does not count
    assert Entry.objects.count() == 2  # nothing is deleted


def test_open_todos_and_notes_are_never_archived(client, user):
    user.entries.create(title="old todo")
    user.entries.create(title="old note", kind="note")
    Entry.objects.update(created_at=timezone.now() - timedelta(days=400))

    home = client.get("/").content.decode()

    assert "old todo" in home and "old note" in home
    assert "The archive is empty." in client.get("/archive/").content.decode()


def test_archive_shows_the_done_label_and_the_date(client, user):
    todo = create_done(user, days_ago=5, title="Telework")
    day = timezone.localtime(todo.done_at)

    html = client.get("/archive/").content.decode()

    assert "DONE" in html
    assert f"done {day.day} {day:%b}" in html


def test_done_todos_show_when_they_are_archived(client, user):
    user.entries.create(title="open")
    assert "auto-archives" not in client.get("/").content.decode()

    create_done(user, title="today")
    create_done(user, days_ago=2, title="two days ago")

    html = client.get("/").content.decode()
    assert "auto-archives in 3 days" in html
    assert "auto-archives in 1 day<" in html


def test_reopen_brings_a_todo_back(client, user):
    todo = create_done(user, days_ago=10, title="Telework")

    html = client.post(f"/entries/{todo.pk}/toggle/", follow=True).content.decode()

    assert "Telework" in html
    assert "Telework" not in client.get("/archive/").content.decode()


def test_deleted_todos_are_in_the_trash_and_not_in_the_archive(client, user):
    create_done(user, days_ago=10, title="Telework", deleted_at=timezone.now())

    assert "Telework" not in client.get("/archive/").content.decode()
    assert "Telework" in client.get("/trash/").content.decode()


# ---------- Settings ----------


def test_settings_are_saved_and_shown_again(client, user):
    response = save_settings(client, archive_days=7, trash_days=7, background="night")

    assert "Settings saved." in response.content.decode()
    saved = UserSettings.objects.get(user=user)
    assert (saved.archive_days, saved.trash_days, saved.background) == (7, 7, "night")

    html = client.get("/settings/").content.decode()
    assert html.count('<option value="7" selected>7 days</option>') == 2

    save_settings(client)  # saving again changes the same row
    assert UserSettings.objects.get(user=user).archive_days == 3


def test_values_that_are_not_in_the_list_are_refused(client):
    response = save_settings(client, trash_days=1)

    assert "field-error" in response.content.decode()
    assert UserSettings.objects.count() == 0


def test_archive_after_7_days(client, user):
    save_settings(client, archive_days=7)
    create_done(user, days_ago=6, title="six days")
    create_done(user, days_ago=7, title="seven days")

    home = client.get("/").content.decode()

    assert "six days" in home
    assert "seven days" not in home


def test_never_archive_also_brings_archived_todos_back(client, user):
    create_done(user, days_ago=100, title="very old")
    assert "very old" not in client.get("/").content.decode()

    save_settings(client, archive_days=0)

    home = client.get("/").content.decode()
    assert "very old" in home
    assert "auto-archives" not in home
    assert "The archive is empty." in client.get("/archive/").content.decode()


def test_empty_trash_after_7_days(client, user):
    save_settings(client, trash_days=7)
    for days in (6, 7):
        deleted_at = timezone.now() - timedelta(days=days)
        user.entries.create(title=f"{days} days", deleted_at=deleted_at)

    html = client.get("/trash/").content.decode()

    assert Entry.objects.get().title == "6 days"
    assert "1 day left" in html
    assert "after 7 days" in html


def test_night_background(client):
    assert 'class="night"' not in client.get("/").content.decode()

    save_settings(client, background="night")

    for page in ("/", "/archive/", "/settings/", "/trash/"):
        assert '<body class="night">' in client.get(page).content.decode()


# ---------- Other users ----------


def test_archive_and_settings_are_private(client, user, django_user_model):
    other = django_user_model.objects.create_user("aron")
    create_done(other, days_ago=10, title="secret plan")
    UserSettings.objects.create(user=other, archive_days=7, background="night")

    html = client.get("/archive/").content.decode()
    assert "secret plan" not in html
    assert "night" not in html

    save_settings(client, archive_days=0)
    assert UserSettings.objects.get(user=other).archive_days == 7
