import pytest
from app.extensions import db
from app.models import AuditLog, ActionType, TARequest, Course, User, Role, UserRole
from datetime import datetime

   
def test_logged_in_admin(client, sample_users):
    admin = sample_users['admin']
    # Login
    response = client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)
    assert response.status_code == 200

    # Create audit log entry
    log = AuditLog(
        user_id=admin.id,
        action_type=ActionType.LOGIN,
        description=f"User {admin.email} logged in"
    )
    db.session.add(log)
    db.session.commit()

    response = client.get('/admin/')  # Admin dashboard shows audit logs
    assert response.status_code == 200
    assert b'Recent Activities' in response.data
    assert ActionType.LOGIN.value.encode() in response.data

def test_create_user_log(client, sample_users):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    response = client.post('/admin/create', data={
        'firstname': 'John',
        'lastname': 'Doe',
        'email': 'john@example.com',
        'confirm_email': 'john@example.com',
        'password': 'Password123!',
        'confirm_password': 'Password123!',
        'roles-0-role': '1',
        'student_number': '12345678',
        'student_program': 'Computer Science',
        'student_year': '2',
        'submit': True
    }, follow_redirects=True)

    assert response.status_code == 200
    response = client.get('/admin/')
    assert response.status_code == 200
    assert b'Account Created' in response.data
    assert b'Admin User' in response.data


def test_update_user_log(client, sample_users):
    admin = sample_users['admin']
    user = sample_users['student']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    response = client.post(f'/admin/user/{user.id}/edit', data={
        'firstname': 'Emily',
        'lastname': 'Abbott',
        'email': 'emilyabbott@example.com',
        'confirm_email': 'emilyabbott@example.com',
        'roles-0-role': '1',
        'roles-1-role': '2',
        'roles-2-role': '3',
        'student_number': '00000000',
        'student_program': 'Statistics',
        'student_year': '3',
        'submit': True
    }, follow_redirects=True)

    assert response.status_code == 200
    response = client.get('/admin/')
    assert response.status_code == 200
    assert b'Account Updated' in response.data
    assert b'Admin User' in response.data


def test_activate_user_log(client, sample_users):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    user_id = sample_users['student'].id
    # First deactivate user to test activation
    client.post(f'/admin/deactivate/{user_id}')
    response = client.post(f'/admin/activate/{user_id}')
    assert response.status_code == 302
    response = client.get('/admin/')
    assert response.status_code == 200
    assert b'Account Activated' in response.data
    assert b'Admin User' in response.data


def test_deactivate_user_log(client, sample_users):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)
    user_id = sample_users['student'].id
    response = client.post(f'/admin/deactivate/{user_id}')
    assert response.status_code == 302
    response = client.get('/admin/')
    assert response.status_code == 200
    assert b'Account Deactivated' in response.data
    assert b'Admin User' in response.data


def test_new_ta_request(client, sample_users, db_session):
    admin = sample_users['admin']
    # Login
    response = client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)
    assert response.status_code == 200

    # Create a new TA request and audit log entry
    course = Course(
        course_code='TEST101',
        title='Test Course',
        section='001',
        term='Winter 2024'
    )
    db_session.add(course)
    db_session.commit()

    request = TARequest(
        instructor_id=admin.id,
        course_id=course.id
    )
    db_session.add(request)

    log = AuditLog(
        user_id=admin.id,
        action_type=ActionType.REQUEST,
        description=f"TA Request created for {course.course_code}"
    )
    db_session.add(log)
    db_session.commit()

    response = client.get('/admin/')  # Admin dashboard shows audit logs
    assert response.status_code == 200
    assert b'Recent Activities' in response.data
    assert ActionType.REQUEST.value.encode() in response.data