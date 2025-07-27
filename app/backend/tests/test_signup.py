# test_signup.py
import pytest
import secrets
import io
from flask import url_for
from app import create_app, db
from app.models import User
from flask_security import verify_password
from flask_login import current_user

def test_signup_get(client, app):
    """Test signup page rendering"""
    response = client.get("/signup")
    assert response.status_code == 200
    assert b'Create your account' in response.data
    assert b'Join our TA allocation system' in response.data

def test_signup_success(client, app):
    """Test successful signup with valid data"""
    data = {
        'firstname': 'John',
        'lastname': 'Doe',
        'email': 'john.doe@gmail.com',
        'password': 'Password123!',
        'password_confirm': 'Password123!',
        'student_number': '12121212',
        'student_program': 'Computer Science',
        'student_year': '4',
    }
    files = {
        'student_profile_picture': (io.BytesIO(b"image content"), 'pic.jpg')
    }

    response = client.post(
        "/signup",
        data={**data, **files},
        content_type='multipart/form-data'
    )

    # Should redirect to build profile
    assert response.status_code == 302
    assert "build-profile" in response.location

    # Verify user creation
    user = User.query.filter_by(email=data['email']).first()
    assert user is not None
    assert user.firstname == 'John'
    assert verify_password('Password123!', user.password)
    assert user.profile_picture_data == b"image content"

def test_signup_validation(client):
    """Test signup validation for various invalid inputs"""
    test_cases = [
        # Missing required fields
        ({
            'firstname': 'Test',
            'lastname': 'User'
        }, b"Create your account"),  # Should stay on signup page
        
        # Invalid password format
        ({
            'firstname': 'Test',
            'lastname': 'User',
            'email': 'test@example.com',
            'password': '123',
            'password_confirm': '123'
        }, b"Create your account"),
        
        # Password mismatch
        ({
            'firstname': 'Test',
            'lastname': 'User',
            'email': 'test@example.com',
            'password': 'Password123!',
            'password_confirm': 'Different123!'
        }, b"Create your account"),

        # Invalid student number
        ({
            'firstname': 'Test',
            'lastname': 'User',
            'email': 'test@example.com',
            'password': 'Password123!',
            'password_confirm': 'Password123!',
            'student_number': '123'
        }, b"Create your account")
    ]

    for test_data, expected_content in test_cases:
        response = client.post(
            "/signup",
            data=test_data,
            content_type='multipart/form-data'
        )
        assert response.status_code == 200
        assert expected_content in response.data

def test_signup_duplicate_check(client, new_user):
    """Test signup with duplicate student number"""
    data = {
        'firstname': 'Another',
        'lastname': 'User',
        'email': 'another@example.com',
        'password': 'Password123!',
        'password_confirm': 'Password123!',
        'student_number': new_user.student_number,  # Duplicate student number
        'student_program': 'Computer Science',
        'student_year': '2'
    }
    
    response = client.post(
        "/signup",
        data=data,
        content_type='multipart/form-data'
    )
    assert response.status_code == 200
    assert b"Create your account" in response.data  # Should stay on signup page

def test_signup_no_profile_picture(client, app):
    """Test signup without profile picture"""
    data = {
        'firstname': 'No',
        'lastname': 'Picture',
        'email': 'no.picture@example.com',
        'password': 'Password123!',
        'password_confirm': 'Password123!',
        'student_number': '11223344',
        'student_program': 'Computer Science',
        'student_year': '2',
        'student_profile_picture': None
    }

    response = client.post(
        "/signup",
        data=data,
        content_type='multipart/form-data'
    )

    # Should redirect to build profile
    assert response.status_code == 302
    assert "build-profile" in response.location
    
    # Verify user creation
    user = User.query.filter_by(email=data['email']).first()
    assert user is not None
    assert user.profile_picture_data is None


