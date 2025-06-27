
import pytest
from app import create_app, db
from app.models import User
from werkzeug.security import generate_password_hash

@pytest.fixture
def client():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "WTF_CSRF_ENABLED": False,
    })
    with app.app_context():
        db.create_all()
        user = User(
            id=1,
            email="abc@gmail.com",
            password_hash=generate_password_hash("pass"),
            theme="light"
        )
        db.session.add(user)
        db.session.commit()
        yield app.test_client()
        db.session.remove()
        db.drop_all()

def test_settings_theme_update(client):
    response = client.post("/settings", data={
        "theme": "dark"
    }, follow_redirects=True)
    assert b"User info updated successfully." in response.data

def test_settings_password_change_success(client):
    response = client.post("/settings", data={
        "old_password": "pass",
        "password": "newpass",
        "confirm_password": "newpass"
    }, follow_redirects=True)
    assert b"Password updated successfully." in response.data

def test_settings_password_change_wrong_old(client):
    response = client.post("/settings", data={
        "old_password": "wrong",
        "password": "newpass",
        "confirm_password": "newpass"
    }, follow_redirects=True)
    assert b"Old password is incorrect." in response.data

def test_settings_password_mismatch(client):
    response = client.post("/settings", data={
        "old_password": "pass",
        "password": "123",
        "confirm_password": "321"
    }, follow_redirects=True)
    assert b"New passwords do not match." in response.data

def test_settings_email_change_to_existing(client):
    # Add another user with the email to conflict with
    other = User(email="taken@gmail.com", password_hash="hash")
    db.session.add(other)
    db.session.commit()

    response = client.post("/settings", data={
        "email": "taken@gmail.com"
    }, follow_redirects=True)
    assert b"Email is already taken." in response.data
