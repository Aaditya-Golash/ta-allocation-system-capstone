import pytest
import io
import json


   
def test_logged_in_admin(client, sample_users):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    response = client.get('/admin/')
    assert response.status_code == 200
    assert b'Logged In' in response.data
    assert b'Admin User' in response.data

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


def test_new_ta_request(app, client, sample_users, sample_course):
    instructor = sample_users['instructor']
    course = sample_course['course']
    course_id = course.id
    # Login
    client.post('/login', data={
        'email': instructor.email,
        'password': 'dummyhash2'
    }, follow_redirects=True)

    # Create New Request
    client.post(f"/instructors/requests/{course_id}", data={
        "course_id": course_id,
        "numTAs": "9",
        "minGPA": "3.2",
        "minGrade": "A-",
        "howRecent": "Within 1 year",
        "academicLevel": "Year 4",
        "mustHaveTaken": "on",
        "hasTAdBefore": "on",
        "minRating": "4.2",
        "roles": ["Grading", "Office Hours"]
    }, follow_redirects=True)

    logout_resp = client.get('/logout', follow_redirects=True)
    assert logout_resp.status_code == 200

    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    response = client.get('/admin/')
    assert response.status_code == 200
    assert b'TA Request Created' in response.data
    assert b'Admin User' in response.data


def test_update_ta_request(app, client, sample_users, sample_course, sample_ta_request):
    instructor = sample_users['instructor']
    course = sample_course['course']
    course_id = course.id
    # Login
    client.post('/login', data={
        'email': instructor.email,
        'password': 'dummyhash2'
    }, follow_redirects=True)

    # Create New Request
    client.post(f"/instructors/requests/{course_id}", data={
        "course_id": course_id,
        "numTAs": "9",
        "minGPA": "3.2",
        "minGrade": "A",
        "howRecent": "Within 1 year",
        "academicLevel": "Year 4",
        "mustHaveTaken": "on",
        "hasTAdBefore": "on",
        "minRating": "4.2",
        "roles": ["Grading", "Office Hours"]
    }, follow_redirects=True)

    logout_resp = client.get('/logout', follow_redirects=True)
    assert logout_resp.status_code == 200

    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    response = client.get('/admin/')
    assert response.status_code == 200
    assert b'TA Request Updated' in response.data
    assert b'Admin User' in response.data


def test_student_application_submitted(client, sample_users, sample_course, sample_ta_assignment, sample_lab_schedule, sample_profile):
    student = sample_users['student']
    client.post('/login', data={
        'email': student.email,
        'password': 'dummyhash1'
    }, follow_redirects=True)

    course = sample_course['course']
    response = client.post(f'/students/apply/{course.id}')
    logout_resp = client.get('/logout', follow_redirects=True)
    assert logout_resp.status_code == 200

    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)
    response = client.get('/admin/')
    print(response.data.decode())
    assert response.status_code == 200
    assert b'TA Application Submitted' in response.data
    assert b'Admin User' in response.data


def test_student_accept_offer_log(client, sample_users, sample_course, sample_ta_assignment, sample_lab_schedule):
    student = sample_users['student']
    client.post('/login', data={
        'email': student.email,
        'password': 'dummyhash1'
    }, follow_redirects=True)

    assignment = sample_ta_assignment
    response = client.post(f'students/accept-offer/{assignment.id}')

    logout_resp = client.get('/logout', follow_redirects=True)
    assert logout_resp.status_code == 200

    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)
    response = client.get('/admin/')
    print(response.data.decode())
    assert response.status_code == 200
    assert b'TA Offer Accepted' in response.data
    assert b'Admin User' in response.data


def test_student_decline_offer_log(client, sample_users, sample_course, sample_ta_assignment, sample_lab_schedule):
    student = sample_users['student']
    client.post('/login', data={
        'email': student.email,
        'password': 'dummyhash1'
    }, follow_redirects=True)

    assignment = sample_ta_assignment
    response = client.post(f'students/decline-offer/{assignment.id}')

    logout_resp = client.get('/logout', follow_redirects=True)
    assert logout_resp.status_code == 200

    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)
    response = client.get('/admin/')
    print(response.data.decode())
    assert response.status_code == 200
    assert b'TA Offer Declined' in response.data
    assert b'Admin User' in response.data
