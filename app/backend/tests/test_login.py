import pytest
import secrets
import io
from flask import url_for
from app import create_app, db
from app.models import User
from flask_security import hash_password
from flask_login import current_user


def test_login_valid_credentials(client, new_user):
    response = client.post("/login", data={
        "email": new_user.email,
        "password": "Password123!"
    })

    assert response.status_code == 302
    assert response.location == "/post-login-router"

    with client:
        client.get("/post-login-router")
        assert current_user.is_authenticated
        assert current_user.email == new_user.email


def test_login_invalid_password(client, new_user):
    response = client.post("/login", data={
        "email": new_user.email,
        "password": "wrongpassword"
    }, follow_redirects=True)
    assert response.status_code == 200
    assert response.location is None
    assert b"Invalid email or password" in response.data  # Adjust to your actual error message


def test_login_empty_credentials(client):
    response = client.post("/login", data={}, follow_redirects=True)
    assert response.status_code == 200
    assert response.location is None
    assert b"Email is required" in response.data or b"Invalid email or password" in response.data


def test_login_whitespace_email_and_password(client):
    response = client.post("/login", data={
        "email": "   ",
        "password": "   "
    }, follow_redirects=True)
    assert response.status_code == 200
    assert response.location is None
    assert b"Invalid email or password" in response.data



def test_login_email_with_spaces(client, new_user):
    response = client.post("/login", data={
        "email": f"  {new_user.email}  ",
        "password": "Password123!"
    }, follow_redirects=True)
    assert response.status_code in (200, 302)
    assert response.location == None


def test_login_password_with_spaces(client, new_user):
    response = client.post("/login", data={
        "email": new_user.email,
        "password": "  Password123!  "
    }, follow_redirects=True)
    
    assert response.status_code == 200
    assert response.location is None  # Login failed, so no redirect
    assert b'bg-red-50 text-red-700' in response.data  # Error message displayed



def test_login_nonexistent_user(client):
    response = client.post("/login", data={
        "email": "nosuchuser@example.com",
        "password": "whatever"
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Specified user does not exist" in response.data
    assert response.location is None


def test_login_inactive_user(client):
    user = User(
        firstname="Inactive",
        lastname="User",
        email="inactive@example.com",
        password=hash_password("inactive123"),
        fs_uniquifier=secrets.token_hex(32),
        active=False
    )
    db.session.add(user)
    db.session.commit()

    response = client.post("/login", data={
        "email": "inactive@example.com",
        "password": "inactive123"
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Account is disabled" in response.data or b"Invalid login" in response.data


def test_login_missing_email(client):
    response = client.post("/login", data={
        "password": "test123"
    }, follow_redirects=True)
    assert response.status_code == 200
    assert response.location is None


def test_login_missing_password(client):
    response = client.post("/login", data={
        "email": "test@example.com"
    }, follow_redirects=True)
    assert response.status_code == 200
    assert response.location is None


def test_login_invalid_email_format(client):
    response = client.post("/login", data={
        "email": "not-an-email",
        "password": "test123"
    }, follow_redirects=True)
    assert response.status_code == 200
    assert response.location is None


def test_password_is_hashed(new_user):
    assert not new_user.password == "password123"
    assert len(new_user.password) > 20


def test_logout(client, new_user):

    db.session.add(new_user)
    db.session.commit()

    # Login
    response = client.post("/login", data={
        "email": new_user.email,
        "password": "Password123!"
    }, follow_redirects=True)
    assert response.status_code == 200

    with client:
        client.get("/")  # Any route to load session
        assert current_user.is_authenticated

        # Logout
        response = client.get("/logout", follow_redirects=True)
        assert response.status_code == 200
        assert b"TA Allocation system" in response.data or b"Streamlining TA assignments for UBCO" in response.data

        # User is logged out
        client.get("/")
        assert not current_user.is_authenticated