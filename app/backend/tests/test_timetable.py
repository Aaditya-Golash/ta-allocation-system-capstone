import pytest
from datetime import datetime, time
from app.models import StudentSchedule, DayOfWeek, TAAssignment, Course, User, Role, UserRole


def test_calendar_access_permissions(client, sample_users):
    instructor = sample_users['instructor']
    client.post('/login', data={
        'email': instructor.email,
        'password': 'dummyhash2'
    }, follow_redirects=True)
    response = client.post('/students/view-assignments')
    assert response.status_code == 403  # Flask-Security uses 403 for unauthorized


def test_student_calendar_view_without_profile(client, sample_users):
    student = sample_users['student']
    response = client.post('/login', data={
        'email': student.email,
        'password': 'dummyhash1'
    }, follow_redirects=True)
    assert response.status_code == 200
    response = client.get('/students/view-assignments')
    assert response.status_code == 302 # Redirect
    assert response.location == ('/students/build-profile')


def test_student_calendar_view(client, sample_users, sample_profile):
    student = sample_users['student']
    response = client.post('/login', data={
        'email': student.email,
        'password': 'dummyhash1'
    }, follow_redirects=True)
    assert response.status_code == 200

    # Check calendar view
    response = client.get('/students/view-assignments')
    assert response.status_code == 200
    assert b'availability-calendar' in response.data
    assert b'calendar-header' in response.data
    assert b'calendar-body' in response.data
    assert b'calendar-legend' in response.data
