import pytest
import secrets
import io
from flask import url_for
from app import create_app, db
from app.models import User
from flask_security import hash_password
from flask_login import current_user

def test_login_valid_credentials(client, new_user):
    """Test successful login with valid credentials"""
    response = client.post("/login", data={
        "email": new_user.email,
        "password": "Password123!"
    })

    # Check redirect to post-login router
    assert response.status_code == 302
    assert response.location == "/post-login-router"

    # Verify authentication state
    with client:
        client.get("/post-login-router")
        assert current_user.is_authenticated
        assert current_user.email == new_user.email

def test_login_inactive_user(client):
    """Test login attempt with inactive/disabled account"""
    # Create inactive user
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

    # Attempt login
    response = client.post("/login", data={
        "email": "inactive@example.com",
        "password": "inactive123"
    }, follow_redirects=True)

    # Verify response
    assert response.status_code == 200
    assert b"Account is disabled" in response.data

    # Verify not authenticated
    with client:
        client.get("/")
        assert not current_user.is_authenticated

def test_logout(client, new_user):
    """Test logout functionality"""
    # Login first
    response = client.post("/login", data={
        "email": new_user.email,
        "password": "Password123!"
    })
    assert response.status_code == 302

    with client:
        # Verify logged in
        client.get("/")
        assert current_user.is_authenticated

        # Logout
        response = client.get("/logout", follow_redirects=True)
        assert response.status_code == 200
        assert b"TA Allocation system" in response.data

        # Verify logged out
        client.get("/")
        assert not current_user.is_authenticated