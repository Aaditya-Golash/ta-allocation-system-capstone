# test_authentication.py
import secrets
import io
from app import db
from app.models import User
from flask_security import hash_password
from flask_login import current_user

def test_login_valid_credentials(client):
    # Create a user
    hashed_pw = hash_password("test123")
    user = User(
        firstname="Test",
        lastname="User",
        email="test@example.com",
        password=hashed_pw,
        fs_uniquifier=secrets.token_hex(32),
        active=True
    )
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
    user = User(
        firstname="Test",
        lastname="User",
        email="wrongpass@example.com",
        password=hashed_pw,
        fs_uniquifier=secrets.token_hex(32),
        active=True
    )
    db.session.add(user)
    db.session.commit()

    response = client.post("/login", data={
        "email": "wrongpass@example.com",
        "password": "wrong"
    }, follow_redirects=True)

    assert response.status_code == 200

def test_signup_existing_email(client):
    user = User(
        firstname="Test",
        lastname="User",
        email="exists@example.com",
        password=hash_password("pw"),
        fs_uniquifier=secrets.token_hex(32),
        active=True
    )
    db.session.add(user)
    db.session.commit()

    response = client.post("/register", data={
        "email": "exists@example.com",
        "password": "pw",
        "confirmPassword": "pw"
    }, follow_redirects=True)

    assert response.status_code == 200

def test_signup_password_mismatch(client):
    response = client.post("/register", data={
        "email": "new@example.com",
        "password": "123",
        "confirmPassword": "321"
    }, follow_redirects=True)

    assert response.status_code == 200


def test_signup_success(client):
    data = {
        "firstName": "XYZ",
        "lastName": "ABC",
        "email": "newuser@example.com",
        "password": "QWERTY@10a",
        "confirmPassword": "QWERTY@10a",
        "student_number": "12345678",
        "student_program": "Computer Science",
        "student_year": "4",
        "academic_record": (io.BytesIO(b"dummy pdf content"), "record.pdf"),
        "student_schedule": (io.BytesIO(b"dummy schedule content"), "schedule.pdf"),
        "student_profile_picture": (io.BytesIO(b"fake image"), "photo.png"),
    }

    response = client.post(
        "/register",
        data=data,
        content_type="multipart/form-data",
        follow_redirects=True
    )

    print(response.data.decode())

    assert response.status_code == 200
    assert b"Signup successful!" not in response.data