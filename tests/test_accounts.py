"""S7: accounts. Everyone sees and changes only their own entries."""

import pytest
from django.test import Client
from django.urls import reverse

from entries.models import Entry

pytestmark = pytest.mark.django_db

SIGNUP = {"username": "newbie", "password1": "floppy-disk-95", "password2": "floppy-disk-95"}


@pytest.fixture
def visitor():
    """A browser that is not logged in."""
    return Client()


@pytest.fixture
def other_entry(django_user_model):
    """A todo that belongs to somebody else."""
    other = django_user_model.objects.create_user("aron", password="retro-pass-95")
    return other.entries.create(title="secret plan")


# ---------- Sign up, log in, log out ----------


def test_signup_creates_the_account_and_logs_in(visitor, django_user_model):
    response = visitor.post("/signup/", SIGNUP, follow=True)

    assert response.redirect_chain[-1][0] == "/"
    assert response.context["user"].username == "newbie"
    assert django_user_model.objects.filter(username="newbie").exists()


@pytest.mark.parametrize(
    "change",
    [{"password2": "different-95"}, {"password1": "", "password2": ""}, {"username": "flors"}],
)
def test_bad_signup_shows_an_error_and_creates_nothing(visitor, user, django_user_model, change):
    response = visitor.post("/signup/", {**SIGNUP, **change})

    assert "field-error" in response.content.decode()
    assert django_user_model.objects.count() == 1  # only the user from the fixture


def test_simple_passwords_are_allowed(visitor, django_user_model):
    visitor.post("/signup/", {"username": "newbie", "password1": "123", "password2": "123"})

    assert django_user_model.objects.get().check_password("123")


def test_login_and_logout(visitor, user):
    response = visitor.post("/login/", {"username": "flors", "password": "retro-pass-95"}, follow=True)
    html = response.content.decode()
    assert "My Todos" in html
    assert "Log out" in html

    response = visitor.post("/logout/", follow=True)
    assert response.redirect_chain[-1][0] == "/login/"
    assert visitor.get("/").status_code == 302


def test_wrong_password_shows_an_error(visitor, user):
    response = visitor.post("/login/", {"username": "flors", "password": "wrong"})

    assert "field-error" in response.content.decode()
    assert not response.context["user"].is_authenticated


# ---------- Visitors who are not logged in ----------


@pytest.mark.parametrize(
    "name",
    [
        "home",
        "edit_entry",
        "delete_entry",
        "toggle_done",
        "restore_entry",
        "delete_forever",
        "trash",
        "empty_trash",
        "archive",
        "calendar",
        "settings",
        "smart_add",
        "save_proposal",
        "save_dump",
        "transcribe",
    ],
)
def test_visitors_are_sent_to_the_login_page(visitor, other_entry, name):
    needs_entry = name.endswith("_entry") or name in ("toggle_done", "delete_forever")
    args = [other_entry.pk] if needs_entry else []
    url = reverse(f"entries:{name}", args=args)

    for response in (visitor.get(url), visitor.post(url, {"title": "x", "kind": "todo"})):
        assert response.status_code == 302
        assert response.url.startswith("/login/")
    assert [entry.title for entry in Entry.objects.all()] == ["secret plan"]


# ---------- Own entries only ----------


def test_users_see_only_their_own_entries_and_progress(client, user, other_entry):
    other_entry.owner.entries.create(title="secret note", kind="note")
    user.entries.create(title="my todo", done=True)

    html = client.get("/").content.decode()

    assert "my todo" in html
    assert "secret" not in html
    assert "1 of 1 done" in html


@pytest.mark.parametrize("action", ["edit", "delete", "toggle"])
def test_other_peoples_entries_give_404(client, other_entry, action):
    url = f"/entries/{other_entry.pk}/{action}/"

    assert client.post(url, {"title": "hacked"}).status_code == 404
    if action != "toggle":  # toggle only accepts POST
        assert client.get(url).status_code == 404

    other_entry.refresh_from_db()  # fails if it was deleted
    assert (other_entry.title, other_entry.done) == ("secret plan", False)


def test_new_entries_belong_to_the_user(client, user):
    client.post("/", {"title": "a todo"})
    client.post("/", {"title": "a note", "kind": "note"})
    client.post("/smart-add/save/", {"title": "from AI", "kind": "todo"})
    client.post(
        "/smart-add/save-list/",
        {
            "dump-TOTAL_FORMS": "1",
            "dump-INITIAL_FORMS": "1",
            "dump-0-include": "on",
            "dump-0-title": "from AI list",
            "dump-0-kind": "todo",
        },
    )

    assert Entry.objects.count() == 4
    assert user.entries.count() == 4


def test_old_entries_go_to_the_first_person_who_signs_up(visitor):
    Entry.objects.create(title="from before accounts")

    visitor.post("/signup/", SIGNUP)
    Client().post("/signup/", {**SIGNUP, "username": "second"})

    assert Entry.objects.get().owner.username == "newbie"
