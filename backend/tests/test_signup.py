import pytest
from flask import url_for
from app.models import User
from app.extensions import db
from werkzeug.security import check_password_hash
import io

@pytest.fixture
def new_user():
    # A user to test
    user = User(
        firstname='Existing',
        lastname='User',
        email='existing@example.com',
        password_hash='hashed_password',
        role='student'
    )
    return user

def test_index(client):
    response = client.get(url_for('auth.index'))
    assert response.status_code == 200
    assert b"index" in response.data.lower()

def test_signup_get(client):
    response = client.get(url_for('auth.signup'))
    assert response.status_code == 200
    assert b"signup" in response.data.lower()

def test_signup_post_success(client, app):
    # New user
    data = {
        'firstname': 'John',
        'lastname': 'Doe',
        'email': 'john.doe@example.com',
        'password': 'password123',
        'student_number': '123456',
        'student_program': 'CS',
        'student_year': '4',
        'student_academic_record': 'record.pdf',
        'student_schedule': 'schedule.pdf',
        'student_profile_picture': 'pic.jpg'
    }
    with app.app_context():
        response = client.post(url_for('auth.signup'), data=data, follow_redirects=True)
        assert response.status_code == 200
        # redirected to index page after signup
        assert b"index" in response.data.lower()

        # Check user added in database
        user = User.query.filter_by(email=data['email']).first()
        assert user is not None
        assert user.firstname == 'John'
    
        # Check password is not a password input from user
        assert user.password_hash != 'password123'
        # Confirm password hash is valid
        assert check_password_hash(user.password_hash, 'password123') is True

def test_signup_post_existing_user(client, app, new_user):
    with app.app_context():
        # Add the existing user todatabase
        db.session.add(new_user)
        db.session.commit()
        data = {
            'firstname': 'Existing',
            'lastname': 'User',
            'email': new_user.email,
            'password': 'password123',
            'student_number': '123456',
            'student_program': 'Bachelor of Science',
            'student_year': '2',
            'student_academic_record': 'record.pdf',
            'student_schedule': 'schedule.pdf',
            'student_profile_picture': 'pic.jpg'
        }

        response = client.post(url_for('auth.signup'), data=data)
        assert response.status_code == 200
        # signup template renders again
        assert b'User already exists' in response.data.lower()

def test_signup_invalid_file_types(client, app):
    data = {
        'firstname': 'Jane',
        'lastname': 'Doe',
        'email': 'jane.doe@example.com',
        'password': 'password456',
        'student_number': '789123',
        'student_program': 'Bachelor of Arts',
        'student_year': '1',
    }
    files = {
        # Wrong extension for academic recod
        'student_academic_record': (io.BytesIO(b"content"), 'record.txt'),
        # Wrong extension for schedule
        'student_schedule': (io.BytesIO(b"content"), 'schedule.docx'),
        # Wrong extension for profile picture
        'student_profile_picture': (io.BytesIO(b"content"), 'pic.gif'),
    }
    with app.app_context():
        response = client.post(
            url_for('auth.signup'),
            data={**data, **files},
            content_type='multipart/form-data'
        )
        assert response.status_code == 200
        assert b'Invalid file type for academic record. Please upload a PDF.' in response.data.lower()
        assert b'Invalid file type for schedule. Please upload a PDF.' in response.data.lower()
        assert b'Invalid file type for profile picture. Allowed types: png, jpg, jpeg.' in response.data.lower()

def test_signup_no_profile_picture(client, app):
    data = {
        'firstname': 'Kilo',
        'lastname': 'Meter',
        'email': 'kilo.meter@example.com',
        'password': 'password123456',
        'student_number': '987654',
        'student_program': 'Bachelor of Science',
        'student_year': '2',
    }
    files = {
        'student_academic_record': (io.BytesIO(b"content"), 'record.pdf'),
        'student_schedule': (io.BytesIO(b"content"), 'schedule.pdf'),
        # No profile picture uploaded (optional)
    }
    with app.app_context():
        response = client.post(
            url_for('auth.signup'),
            data={**data, **files},
            content_type='multipart/form-data',
            follow_redirects=True
        )
        assert response.status_code == 200
        assert b"index" in response.data.lower()
        
        # Confirm user was created without profile pic
        user = User.query.filter_by(email=data['email']).first()
        assert user is not None
        assert user.student_profile_picture is None
