import pytest
from flask import url_for
from app.models import User, StudentProfile, Course, TAApplication, ApplicationStatus
from app.extensions import db
import json
import io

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


def test_profile_editing_flow(client, init_database, test_user):
    """Test the complete profile building and editing flow"""
    # Login the test user
    client.post(url_for('security.login'), data={
        'email': test_user.email,
        'password': 'password123'
    }, follow_redirects=True)

    # First submit a profile
    initial_data = get_valid_profile_data(test_user)
    response = client.post(url_for('students.submit_profile'), data=initial_data, follow_redirects=True)
    assert response.status_code == 200

    # Verify initial profile was saved
    profile = StudentProfile.query.filter_by(user_id=test_user.id).first()
    assert profile is not None
    assert profile.course_pref['first'] == 'COSC'
    assert profile.course_pref['second'] == 'MATH'
    assert profile.course_pref['third'] == 'DATA'
    assert 'Python' in profile.skill['programming']

    # Then get the build profile page to edit
    response = client.get(url_for('students.build_profile'))
    assert response.status_code == 200
    assert b'Build Your Profile' in response.data

    # Submit updated profile data
    updated_data = initial_data.copy()
    updated_data['skills_qualifications'] = 'Python, Java, React'
    updated_data['hours_per_week'] = '15'
    
    response = client.post(url_for('students.submit_profile'), data=updated_data, follow_redirects=True)
    assert response.status_code == 200

    # Verify changes in database
    profile = StudentProfile.query.filter_by(user_id=test_user.id).first()
    assert 'React' in profile.skill['programming']
    assert profile.ta_experience['hours_per_week'] == 15


def test_profile_picture_handling(client, init_database, test_user):
    """Test profile picture upload"""
    # Login the test user
    client.post(url_for('security.login'), data={
        'email': test_user.email,
        'password': 'password123'
    }, follow_redirects=True)

    # Test valid image upload
    data = get_valid_profile_data(test_user)
    data['profile_picture'] = (io.BytesIO(b"fake image data"), 'test.jpg')
    
    response = client.post(url_for('students.submit_profile'), data=data, follow_redirects=True)
    assert response.status_code == 200

    # Verify image was saved
    user = User.query.get(test_user.id)
    assert user.profile_picture_data == b"fake image data"


def test_error_handling(client, init_database, test_user):
    """Test error handling and validation"""
    # Login the test user
    client.post(url_for('security.login'), data={
        'email': test_user.email,
        'password': 'password123'
    }, follow_redirects=True)

    # Test missing required fields
    data = get_valid_profile_data(test_user)
    for field in ['name', 'email', 'student_number', 'program']:
        invalid_data = data.copy()
        del invalid_data[field]
        response = client.post(url_for('students.submit_profile'), data=invalid_data, follow_redirects=True)
        assert response.status_code == 400
        assert f"{field.replace('_', ' ').title()} is required".encode() in response.data

    # Test invalid email format
    data = get_valid_profile_data(test_user)
    data['email'] = 'invalid-email'
    response = client.post(url_for('students.submit_profile'), data=data, follow_redirects=True)
    assert response.status_code == 400
    assert b"Invalid email format" in response.data

    # Test invalid JSON in availability data
    data = get_valid_profile_data(test_user)
    data['availability_data'] = "invalid json"
    response = client.post(url_for('students.submit_profile'), data=data, follow_redirects=True)
    assert response.status_code == 400
    assert b"Invalid availability data format" in response.data

    # Test duplicate course preferences
    data = get_valid_profile_data(test_user)
    data['second_preference'] = data['first_preference']
    response = client.post(url_for('students.submit_profile'), data=data, follow_redirects=True)
    assert response.status_code == 400
    assert b"Course preferences must be unique" in response.data


def test_ta_application_flow(client, init_database, test_user):
    """Test the complete TA application flow"""
    # Login and create profile
    client.post(url_for('security.login'), data={
        'email': test_user.email,
        'password': 'password123'
    }, follow_redirects=True)

    # Submit profile
    profile_data = get_valid_profile_data(test_user)
    client.post(url_for('students.submit_profile'), data=profile_data, follow_redirects=True)

    # Create a test course
    course = Course(
        course_code='COSC 111',
        title='Programming I',
        section='001',
        term='2024W1',
        instructor_id=test_user.id,
        is_active=True
    )
    db.session.add(course)
    db.session.commit()

    # Apply for the course
    response = client.post(url_for('students.apply_to_course', course_id=course.id), follow_redirects=True)
    assert response.status_code == 200

    # Verify application was created
    application = TAApplication.query.filter_by(student_id=test_user.id, course_id=course.id).first()
    assert application is not None
    assert application.status == ApplicationStatus.Pending 