import pytest
from flask import url_for
from app.models import User, StudentProfile
from app.extensions import db
import json

def create_test_user():
    """Create and persist a standalone test user (for model tests)."""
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

def get_valid_profile_data(test_user):
    """Helper: returns a dict of valid form data for submit_profile."""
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
        'availability_data': json.dumps({
            'monday_9:00': True,
            'wednesday_14:00': True,
            'friday_11:00': True
        })
    }

def test_student_profile_model(client, init_database):
    """Test StudentProfile model creation, JSON fields, and relationship."""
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

def test_build_profile_route_get(client, init_database, test_user):
    """GET /students/build_profile shows the form."""
    client.post(url_for('security.login'),
                data={'email': test_user.email, 'password': 'password123'},
                follow_redirects=True)

    rv = client.get(url_for('students.build_profile'))
    assert rv.status_code == 200
    assert b'Build Your Profile' in rv.data
    assert b'Personal Information' in rv.data
    assert b'Academic Information' in rv.data

def test_build_profile_route_post(client, init_database, test_user):
    """POST valid data to /students/submit_profile creates a profile."""
    client.post(url_for('security.login'),
                data={'email': test_user.email, 'password': 'password123'},
                follow_redirects=True)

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


def test_availability_calendar(client, init_database, test_user):
    """Submitted availability_data is saved to profile.availability."""
    client.post(url_for('security.login'),
                data={'email': test_user.email, 'password': 'password123'},
                follow_redirects=True)

    data = get_valid_profile_data(test_user)
    availability_data = {'tuesday_10:00': True, 'thursday_15:00': True}
    data['availability_data'] = json.dumps(availability_data)

    rv = client.post(url_for('students.submit_profile'),
                     data=data,
                     follow_redirects=True)
    assert rv.status_code == 200

    profile = StudentProfile.query.filter_by(user_id=test_user.id).first()
    assert profile.availability == availability_data

def test_skills_management(client, init_database, test_user):
    """Comma–separated skills are parsed and stored in JSON correctly."""
    client.post(url_for('security.login'),
                data={'email': test_user.email, 'password': 'password123'},
                follow_redirects=True)

    data = get_valid_profile_data(test_user)
    skills = ['Python', 'Java', 'SQL']
    data['skills_qualifications'] = ', '.join(skills)

    rv = client.post(url_for('students.submit_profile'),
                     data=data,
                     follow_redirects=True)
    assert rv.status_code == 200

    profile = StudentProfile.query.filter_by(user_id=test_user.id).first()
    saved = profile.skill.get('programming', [])
    for s in skills:
        assert s in saved

def test_course_preferences(client, init_database, test_user):
    """
    Duplicate course preferences currently raise a ValueError
    in our save_student_profile logic, so we assert that.
    """
    client.post(url_for('security.login'),
                data={'email': test_user.email, 'password': 'password123'},
                follow_redirects=True)

    # First, valid preferences
    data = get_valid_profile_data(test_user)
    rv = client.post(url_for('students.submit_profile'),
                     data=data,
                     follow_redirects=True)
    assert rv.status_code == 200

    # Now duplicate preference → we expect a ValueError
    data['second_preference'] = 'COSC'
    with pytest.raises(ValueError) as exc:
        client.post(url_for('students.submit_profile'),
                    data=data,
                    follow_redirects=True)
    assert 'Duplicate course preferences selected' in str(exc.value)
    
def test_profile_validation(client, init_database, test_user):
    """Missing or malformed fields flash an error and re-render the form."""
    client.post(url_for('security.login'),
                data={'email': test_user.email, 'password': 'password123'},
                follow_redirects=True)

    # 1) Missing student_number
    bad = get_valid_profile_data(test_user)
    bad.pop('student_number')
    rv = client.post(url_for('students.submit_profile'),
                     data=bad,
                     follow_redirects=True)
    assert rv.status_code == 200
    assert b'Student Number is required' in rv.data

    # 2) Invalid email
    bad = get_valid_profile_data(test_user)
    bad['email'] = 'not-an-email'
    rv = client.post(url_for('students.submit_profile'),
                     data=bad,
                     follow_redirects=True)
    assert rv.status_code == 200
    assert b'Invalid email format' in rv.data

