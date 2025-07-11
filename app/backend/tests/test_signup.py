# test_signup.py
import pytest
import secrets
import io
from flask import url_for
from app import create_app, db
from app.models import User
from flask_security import hash_password, verify_password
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
def new_user():
    return User(
        firstname='Existing',
        lastname='User',
        email='existing@gmail.com',
        password='hashed_password',
        fs_uniquifier=secrets.token_hex(32)
    )


def test_signup_password_mismatch(client):
    data = {
        'firstname': 'Mismatch',
        'lastname': 'Test',
        'email': 'mismatch@example.com',
        'password': 'password123',
        'password_confirm': 'password321',
        'student_number': '12345678',
        'student_program': 'Computer Science',
        'student_year': '2',
    }

    response = client.post(
        '/user_register',
        data=data,
        content_type='multipart/form-data',
        follow_redirects=True
    )

    assert response.status_code == 200

    # The flash message
    assert b"Passwords do not match" in response.data
    assert response.location is None # No redirect occurred

    # No user was created
    from app.models import User
    user = User.query.filter_by(email=data['email']).first()
    assert user is None


def test_signup_get(client, app):
    with app.test_request_context():
        response = client.get(url_for('auth.user_register'))
    assert response.status_code == 200
    assert b'Create your account' in response.data
    assert b'Join our TA allocation system and start your journey' in response.data


def test_signup_post_success(client, app):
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
            response = client.post(
                url_for('auth.user_register'),
                data={**data, **files},
                content_type='multipart/form-data',
                follow_redirects=False
            )

        assert response.status_code == 302

        user = User.query.filter_by(email=data['email']).first()
        assert user is not None
        assert user.firstname == 'John'
        assert user.password != 'password123'
        assert verify_password('password123', user.password)
        assert user.profile_picture_data is not None


def test_signup_missing_email(client):
    data = {
        'firstname': 'No',
        'lastname': 'Email',
        'password': 'test1234',
        'password_confirm': 'test1234',
        'student_number': '99999999',
        'student_program': 'CS',
        'student_year': '3',
    }

    response = client.post(
        "/user_register",
        data=data,
        content_type='multipart/form-data',
        follow_redirects=True
    )

    assert response.status_code == 200
    assert response.location is None # No redirect occurred


def test_signup_post_existing_user(client, app, new_user):
    with app.app_context():
        db.session.add(new_user)
        db.session.commit()

        data = {
            'firstname': 'Existing',
            'lastname': 'User',
            'email': new_user.email,
            'password': 'password123',
            'password_confirm': 'password123',
            'student_number': '12345678',
            'student_program': 'Computer Science',
            'student_year': '2',
        }
        files = {
            'student_profile_picture': (io.BytesIO(b"dummy"), 'pic.jpg')
        }

        with app.test_request_context():
            response = client.post(
                url_for('auth.user_register'),
                data={**data, **files},
                content_type='multipart/form-data'
            )

        assert response.status_code == 200
        error_message = response.get_data(as_text=True)
        assert "is already associated with an account" in error_message


def test_signup_invalid_email_format(client):
    data = {
        'firstname': 'Bad',
        'lastname': 'Email',
        'email': 'not-an-email',
        'password': '12345678',
        'password_confirm': '12345678',
        'student_number': '12312312',
        'student_program': 'CS',
        'student_year': '1',
    }

    response = client.post(
        "/user_register",
        data=data,
        content_type='multipart/form-data',
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Invalid email address" in response.data
       

def test_signup_invalid_file_types(client, app):
    data = {
        'firstname': 'Jane',
        'lastname': 'Doe',
        'email': 'jane.doe@gmail.com',
        'password': 'password456',
        'password_confirm': 'password456',
        'student_number': '78912345',
        'student_program': 'Computer Science',
        'student_year': '1',
    }
    files = {
        'student_profile_picture': (io.BytesIO(b"content"), 'pic.gif')
    }

    with app.app_context():
        with app.test_request_context():
            response = client.post(
                url_for('auth.user_register'),
                data={**data, **files},
                content_type='multipart/form-data',
                follow_redirects=False
            )

        assert response.status_code == 200
        error_message = response.get_data(as_text=True)
        assert "Only jpg, jpeg, or png images are allowed." in error_message

    
def test_signup_password_complexity(client):
    data = {
        'firstname': 'Complex',
        'lastname': 'Password',
        'email': 'complex.password@example.com',
        'password': "bad_password",
        'password_confirm': "bad_password",
        'student_number': '12345678',
        'student_program': 'Computer Science',
        'student_year': '2',
    }

    response = client.post(
        "/user_register",
        data=data,
        content_type='multipart/form-data',
        follow_redirects=True
    )

    assert response.status_code == 200
    assert response.location is None  # No redirect occurred


def test_signup_no_profile_picture(client, app):
    data = {
        'firstname': 'Kilo',
        'lastname': 'Meter',
        'email': 'kilo.meter@gmail.com',
        'password': 'password123456',
        'password_confirm': 'password123456',
        'student_number': '98765432',
        'student_program': 'Computer Science',
        'student_year': '2',
    }
    files = {}

    with app.app_context():
        with app.test_request_context():
            response = client.post(
                url_for('auth.user_register'),
                data={**data, **files},
                content_type='multipart/form-data',
                follow_redirects=True
            )

        assert response.status_code == 200
        success_message = response.get_data(as_text=True)
        assert "Signup successful!" not in success_message

        user = User.query.filter_by(email=data['email']).first()
        assert user is not None
        assert user.profile_picture_data is None

