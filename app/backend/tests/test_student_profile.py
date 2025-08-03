import pytest
from flask import url_for
from app.models import User, StudentProfile
from app.extensions import db
import json

def create_test_user():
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
    return user

def test_student_profile_model(client, init_database):
    """Test StudentProfile model creation and relationships"""
    user = create_test_user()

    profile = StudentProfile(
        user_id=user.id,
        name=f"{user.firstname} {user.lastname}",
        student_number="12345678",
        year_of_study="3",
        program="Computer Science",
        degree="Bachelor",
        faculty="Science",
        ta_experience={"previous_courses": ["COSC 111", "COSC 121"]},
        skill={"programming": ["Python", "Java"]},
        course_pref={"first": "COSC", "second": "MATH", "third": "DATA"},
        application_info={"hours_per_week": 10, "term": "Fall 2024"}
    )
    db.session.add(profile)
    db.session.commit()

    assert profile.user == user
    assert isinstance(profile.ta_experience, dict)
    assert isinstance(profile.skill, dict)
    assert isinstance(profile.course_pref, dict)
    assert isinstance(profile.application_info, dict)

def get_valid_profile_data(test_user):
    """Helper function to get valid profile data"""
    return {
        'name': f'{test_user.firstname} {test_user.lastname}',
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
        'other_positions': 'no',
        'availability_data': json.dumps({'monday_9:00': True})
    }

def test_build_profile_route_post(client, init_database, test_user):
    client.post(url_for('security.login'), data={
        'email': test_user.email,
        'password': 'password123'
    }, follow_redirects=True)

    response = client.post(
        url_for('students.submit_profile'),
        data=get_valid_profile_data(test_user),
        follow_redirects=True
    )
    assert response.status_code == 200

    profile = StudentProfile.query.filter_by(user_id=test_user.id).first()
    assert profile is not None
    assert profile.course_pref['first'] == 'COSC'
    assert 'Python' in profile.skill.get('programming', [])
