# app/backend/tests/test_signup.py

import pytest
import secrets
import io
from flask import url_for
from flask_security import verify_password
from app.models import User
from app.extensions import security
from app.backend.forms.signup_form import ExtendedRegisterForm
from app import db

@pytest.fixture(autouse=True)
def override_register_form(app):
    # ensure Flask-Security uses your ExtendedRegisterForm
    app.config["SECURITY_REGISTER_FORM"] = ExtendedRegisterForm

@pytest.fixture
def new_user():
    return User(
        firstname="Existing",
        lastname="User",
        email="existing@gmail.com",
        password="hashed_password",
        fs_uniquifier=secrets.token_hex(32)
    )

def test_signup_get(client):
    response = client.get(url_for("auth.user_register"))
    assert response.status_code == 200
    assert b"<form method=\"POST\"" in response.data
    assert b"Email" in response.data

def test_signup_post_success(client):
    data = {
        "firstname": "John",
        "lastname": "Doe",
        "email": "john.doe@gmail.com",
        "password": "password123",
        "password_confirm": "password123",
        "student_number": "12345678",
        "student_program": "Computer Science",
        "student_year": "4",
    }
    files = {
        "student_profile_picture": (io.BytesIO(b"image content"), "pic.jpg")
    }

    response = client.post(
        url_for("auth.user_register"),
        data={**data, **files},
        content_type="multipart/form-data",
        follow_redirects=False
    )
    assert response.status_code == 302

    user = User.query.filter_by(email=data["email"]).first()
    assert user is not None
    assert user.firstname == "John"
    assert user.password != "password123"
    assert verify_password("password123", user.password)
    assert user.profile_picture_data is not None

def test_signup_post_existing_user(client, new_user):
    db.session.add(new_user)
    db.session.commit()

    data = {
        "firstname": "Existing",
        "lastname": "User",
        "email": new_user.email,
        "password": "password123",
        "password_confirm": "password123",
        "student_number": "12345678",
        "student_program": "Computer Science",
        "student_year": "2",
    }
    files = {
        "student_profile_picture": (io.BytesIO(b"dummy"), "pic.jpg")
    }

    response = client.post(
        url_for("auth.user_register"),
        data={**data, **files},
        content_type="multipart/form-data"
    )
    assert response.status_code == 200
    assert "is already associated with an account" in response.get_data(as_text=True)

def test_signup_invalid_file_types(client):
    data = {
        "firstname": "Jane",
        "lastname": "Doe",
        "email": "jane.doe@gmail.com",
        "password": "password456",
        "password_confirm": "password456",
        "student_number": "78912345",
        "student_program": "Computer Science",
        "student_year": "1",
    }
    files = {
        "student_profile_picture": (io.BytesIO(b"content"), "pic.gif")
    }

    response = client.post(
        url_for("auth.user_register"),
        data={**data, **files},
        content_type="multipart/form-data",
        follow_redirects=False
    )
    assert response.status_code == 200
    assert "Only jpg, jpeg, or png images are allowed." in response.get_data(as_text=True)

def test_signup_no_profile_picture(client):
    data = {
        "firstname": "Kilo",
        "lastname": "Meter",
        "email": "kilo.meter@gmail.com",
        "password": "password123456",
        "password_confirm": "password123456",
        "student_number": "98765432",
        "student_program": "Computer Science",
        "student_year": "2",
    }

    response = client.post(
        url_for("auth.user_register"),
        data=data,
        content_type="multipart/form-data",
        follow_redirects=True
    )
    assert response.status_code == 200
    # Expect no success flash
    assert "Signup successful!" not in response.get_data(as_text=True)

    user = User.query.filter_by(email=data["email"]).first()
    assert user is not None
    assert user.profile_picture_data is None