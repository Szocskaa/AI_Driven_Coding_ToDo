"""S0 smoke tests: the app starts and the start page renders."""

import pytest

pytestmark = pytest.mark.django_db


def test_start_page_loads(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "base.html" in [t.name for t in response.templates]


def test_admin_login_page_loads(client):
    response = client.get("/admin/login/")

    assert response.status_code == 200
