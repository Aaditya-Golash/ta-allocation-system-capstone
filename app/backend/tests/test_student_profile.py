import pytest
from flask import url_for
from app.models import User, StudentProfile
from app.extensions import db
import json
from io import BytesIO

def test_student_profile_model(client, init_database):
    """Test StudentProfile model creation and relationships"""
    # Create a test user
    user = User(
        email="test@example.com",
        firstname="Test",
        lastname="User",
        password="password123",
        student_number="12345678",
        student_program="Computer Science",
        student_year=3,
        fs_uniquifier="unique123"
    )
    db.session.add(user)
    db.session.commit()

    # Create a student profile
    profile = StudentProfile(
        user_id=user.id,
        ta_experience={"previous_courses": ["COSC 111", "COSC 121"]},
        skill={"programming": ["Python", "Java"]},
        course_pref={"first": "COSC", "second": "MATH", "third": "DATA"},
        application_info={"hours_per_week": 10, "term": "Fall 2024"}
    )
    db.session.add(profile)
    db.session.commit()

    # Test relationships
    assert profile.user == user
    assert profile in db.session.query(StudentProfile).all()

    # Test JSON fields
    assert isinstance(profile.ta_experience, dict)
    assert isinstance(profile.skill, dict)
    assert isinstance(profile.course_pref, dict)
    assert isinstance(profile.application_info, dict)

def test_build_profile_route_get(client, init_database, test_user):
    """Test accessing the build profile page"""
    # Login the test user
    client.post(url_for('security.login'), data={
        'email': test_user.email,
        'password': 'password123'
    }, follow_redirects=True)

    # Access build profile page
    response = client.get(url_for('students.build_profile'))
    assert response.status_code == 200
    assert b'Build Your Profile' in response.data
    assert b'Personal Information' in response.data
    assert b'Academic Information' in response.data

def get_valid_profile_data(test_user):
    """Helper function to get valid profile data"""
    return {
        'name': 'Test User',
        'email': test_user.email,
        'student_number': '12345678',
        'program': 'Computer Science',
        'year_of_study': '3',
        'degree': 'Bachelor',
        'faculty': 'Science',
        'first_preference': 'COSC',
        'second_preference': 'MATH',
        'third_preference': 'DATA',
        'previous_ta_experience': 'COSC 111 Lab TA',
        'skills_qualifications': 'Python, Java, C++',
        'position_type': 'UTA',
        'term_applying': 'Fall 2024',
        'hours_per_week': '10',
        'resides_in_kelowna': 'yes',
        'residence_status': 'Canadian_Resident',
        'full_time_student': 'yes',
        'other_positions': 'no'
    }

def test_build_profile_route_post(client, init_database, test_user):
    """Test submitting profile data"""
    # Login the test user
    client.post(url_for('security.login'), data={
        'email': test_user.email,
        'password': 'password123'
    }, follow_redirects=True)

    # Submit profile
    response = client.post(
        url_for('students.submit_profile'),
        data=get_valid_profile_data(test_user),
        follow_redirects=True
    )
    assert response.status_code == 200

    # Verify profile was saved
    profile = StudentProfile.query.filter_by(user_id=test_user.id).first()
    assert profile is not None
    assert profile.course_pref['first'] == 'COSC'
    assert profile.course_pref['second'] == 'MATH'
    assert profile.course_pref['third'] == 'DATA'
    assert 'Python' in profile.skill['programming']

def test_profile_validation(client, init_database, test_user):
    """Test profile data validation"""
    # Login the test user
    client.post(url_for('security.login'), data={
        'email': test_user.email,
        'password': 'password123'
    }, follow_redirects=True)

    # Test missing required fields
    invalid_data = {
        'name': 'Test User',
        'email': test_user.email
        # Missing other required fields
    }
    response = client.post(
        url_for('students.submit_profile'),
        data=invalid_data,
        follow_redirects=True
    )
    assert response.status_code == 400
    assert b'Student Number is required' in response.data

    # Test invalid email format
    invalid_data = get_valid_profile_data(test_user)
    invalid_data['email'] = 'invalid-email'
    response = client.post(
        url_for('students.submit_profile'),
        data=invalid_data,
        follow_redirects=True
    )
    assert response.status_code == 400
    assert b'Invalid email format' in response.data

def test_profile_picture_upload(client, init_database, test_user):
    """Test profile picture upload functionality"""
    # Login the test user
    client.post(url_for('security.login'), data={
        'email': test_user.email,
        'password': 'password123'
    }, follow_redirects=True)

    # Create test image data
    image_data = b'Test image data'
    
    # Submit profile with image
    data = get_valid_profile_data(test_user)
    data['profile_picture'] = (BytesIO(image_data), 'test.jpg')
    response = client.post(
        url_for('students.submit_profile'),
        data=data,
        content_type='multipart/form-data',
        follow_redirects=True
    )
    assert response.status_code == 200

    # Verify image was saved
    user = User.query.get(test_user.id)
    assert user.profile_picture_data == image_data

def test_availability_calendar(client, init_database, test_user):
    """Test availability calendar functionality"""
    # Login the test user
    client.post(url_for('security.login'), data={
        'email': test_user.email,
        'password': 'password123'
    }, follow_redirects=True)

    # Test submitting availability data
    data = get_valid_profile_data(test_user)
    availability_data = {
        'monday_9:00': True,
        'wednesday_14:00': True,
        'friday_11:00': True
    }
    data['availability_data'] = json.dumps(availability_data)
    response = client.post(
        url_for('students.submit_profile'),
        data=data,
        follow_redirects=True
    )
    assert response.status_code == 200

    # Verify availability was saved
    profile = StudentProfile.query.filter_by(user_id=test_user.id).first()
    assert profile.availability == availability_data

def test_skills_management(client, init_database, test_user):
    """Test skills management functionality"""
    # Login the test user
    client.post(url_for('security.login'), data={
        'email': test_user.email,
        'password': 'password123'
    }, follow_redirects=True)

    # Test adding skills
    data = get_valid_profile_data(test_user)
    skills_data = ['Python', 'Java', 'SQL']
    data['skills_qualifications'] = ', '.join(skills_data)
    response = client.post(
        url_for('students.submit_profile'),
        data=data,
        follow_redirects=True
    )
    assert response.status_code == 200

    # Verify skills were saved
    profile = StudentProfile.query.filter_by(user_id=test_user.id).first()
    assert all(skill in profile.skill['programming'] for skill in skills_data)

def test_course_preferences(client, init_database, test_user):
    """Test course preferences functionality"""
    # Login the test user
    client.post(url_for('security.login'), data={
        'email': test_user.email,
        'password': 'password123'
    }, follow_redirects=True)

    # Test setting course preferences
    data = get_valid_profile_data(test_user)
    response = client.post(
        url_for('students.submit_profile'),
        data=data,
        follow_redirects=True
    )
    assert response.status_code == 200

    # Verify preferences were saved
    profile = StudentProfile.query.filter_by(user_id=test_user.id).first()
    assert profile.course_pref['first'] == 'COSC'
    assert profile.course_pref['second'] == 'MATH'
    assert profile.course_pref['third'] == 'DATA'

    # Test duplicate preferences
    data['second_preference'] = 'COSC'  # Duplicate
    response = client.post(
        url_for('students.submit_profile'),
        data=data,
        follow_redirects=True
    )
    assert response.status_code == 400
    assert b'Course preferences must be unique' in response.data 