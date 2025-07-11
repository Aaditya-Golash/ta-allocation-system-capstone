import pytest
import secrets
import io
from flask import url_for
from app import create_app, db
from app.models import User
from flask_security import hash_password
from flask_login import current_user

@pytest.fixture
def app():
    app = create_app({
        "TESTING": True,
        "WTF_CSRF_ENABLED": False,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"
    })
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def new_user(app, client):
    data = {
        'firstname': 'John',
        'lastname': 'Doe',
        'email': 'john.doe@gmail.com',
        'password': 'password123',
        'password_confirm': 'password123',
        'student_number': '12345678',
        'student_program': 'Computer Science',
        'student_year': '4',
    }
    files = {
        'student_profile_picture': (io.BytesIO(b"image content"), 'pic.jpg')
    }

    with app.app_context():
        with app.test_request_context():
            client.post(
                url_for('auth.user_register'),
                data={**data, **files},
                content_type='multipart/form-data',
                follow_redirects=False
            )
    return User.query.filter_by(email=data['email']).first()


def test_login_valid_credentials(client):
    # Create a user
    hashed_pw = hash_password("test123")
    user = User(firstname = "Test", lastname = "User", email="test@example.com", password=hashed_pw, fs_uniquifier=secrets.token_hex(32), active=True)
    db.session.add(user)
    db.session.commit()

    response = client.post("/login", data={
        "email": "test@example.com",
        "password": "test123"
    })

    assert response.status_code == 302
    assert response.location == "/post-login-router"

    with client:
        client.get("/post-login-router")
        assert current_user.is_authenticated
        assert current_user.email == "test@example.com"


def test_login_invalid_password(client):
    hashed_pw = hash_password("correct")
    user = User(firstname = "Test", lastname = "User", email="wrongpass@example.com", password=hashed_pw, fs_uniquifier=secrets.token_hex(32), active=True)
    db.session.add(user)
    db.session.commit()

    response = client.post("/login", data={
        "email": "wrongpass@example.com",
        "password": "wrong"
    }, follow_redirects=True)

    assert response.status_code == 200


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
        "password": "password123"
    }, follow_redirects=True)
    assert response.status_code == 200

    with client:
        client.get("/")  # Any route to load session
        from flask_login import current_user
        assert current_user.is_authenticated

        # Logout
        response = client.get("/logout", follow_redirects=True)
        assert response.status_code == 200
        assert b"TA Allocation system" in response.data or b"Streamlining TA assignments for UBCO" in response.data

        # User is logged out
        client.get("/")
        assert not current_user.is_authenticated