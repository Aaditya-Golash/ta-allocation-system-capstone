import pytest
from flask import url_for
from app.models import User
from app.extensions import db
from werkzeug.security import check_password_hash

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
            'student_program': 'CS',
            'student_year': '2',
            'student_academic_record': 'record.pdf',
            'student_schedule': 'schedule.pdf',
            'student_profile_picture': 'pic.jpg'
        }

        response = client.post(url_for('auth.signup'), data=data)
        assert response.status_code == 200
        # signup template renders again
        assert b'user already exists' in response.data.lower()

