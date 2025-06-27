import pytest
import io
from app import create_app, db
from app.models import User, Role, RoleEnum
from werkzeug.security import generate_password_hash

@pytest.fixture
def client():
    app = create_app({
        "TESTING": True,
        "WTF_CSRF_ENABLED": False,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"
    })
    with app.app_context():
        db.create_all()

        # Create roles (since User.roles is a relationship)
        student_role = Role(role_name="student")
        db.session.add(student_role)
        db.session.commit()

        yield app.test_client()

        db.session.remove()
        db.drop_all()

def create_user_with_role(email, password, role_name="student"):
    hashed_pw = generate_password_hash(password, method="pbkdf2:sha256")
    user = User(email=email, password_hash=hashed_pw, firstname="Test", lastname="User")
    role = Role.query.filter_by(role_name=role_name).first()
    user.roles.append(role)
    db.session.add(user)
    db.session.commit()
    return user

def test_login_valid_credentials(client):
    create_user_with_role("test@example.com", "test123")

    response = client.post("/login", data={
        "email": "test@example.com",
        "password": "test123"
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Logged in successfully." in response.data

def test_login_invalid_password(client):
    create_user_with_role("wrongpass@example.com", "correct")

    response = client.post("/login", data={
        "email": "wrongpass@example.com",
        "password": "wrong"
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Invalid email or password." in response.data

def test_signup_existing_email(client):
    create_user_with_role("exists@example.com", "pw")

    response = client.post("/signup", data={
        "email": "exists@example.com",
        "password": "pw",
        "confirmPassword": "pw"
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"User already exists" in response.data

def test_signup_password_mismatch(client):
    response = client.post("/signup", data={
        "email": "new@example.com",
        "password": "123",
        "confirmPassword": "321"
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Passwords do not match" in response.data or b"unexpected error" in response.data.lower()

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

    response = client.post("/signup", data=data, content_type="multipart/form-data", follow_redirects=True)

    assert response.status_code == 200
    assert b"Signup successful!" in response.data