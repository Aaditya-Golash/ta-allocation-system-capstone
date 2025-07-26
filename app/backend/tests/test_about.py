import pytest
from flask import url_for
from flask_login import login_user

from app.backend.tests.conftest import new_user


def test_about_redirects_if_not_logged_in(client):
    response = client.get("/support/about", follow_redirects=False)
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_about_accessible_when_logged_in(client, new_user):
    client.post("/login", data={
        "email": new_user.email,
        "password": "Password123!"
    }, follow_redirects=True)

    response = client.get("/support/about")
    assert response.status_code == 200


def test_github_links_present(client, new_user):
    client.post("/login", data={
        "email": new_user.email,
        "password": "Password123!"
    }, follow_redirects=True)

    response = client.get("/support/about")

    assert b"https://github.com/gabe-matu" in response.data
    assert b"https://github.com/joyfuluj" in response.data
    assert b"https://github.com/SammieScully" in response.data
    assert b"https://github.com/Aaditya-Golash" in response.data
    assert b"https://github.com/jessica545" in response.data
    assert b"https://github.com/JoshuaWard9080" in response.data
