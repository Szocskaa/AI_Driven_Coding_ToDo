"""Shared test setup: almost every page needs a logged-in user."""

import pytest


@pytest.fixture(autouse=True)
def fast_passwords(settings):
    """Real password hashing is slow on purpose; tests don't need that."""
    settings.PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]


@pytest.fixture
def user(django_user_model, db):
    return django_user_model.objects.create_user("flors", password="retro-pass-95")


@pytest.fixture
def client(client, user):
    """The normal test browser, but already logged in as `user`."""
    client.force_login(user)
    return client
