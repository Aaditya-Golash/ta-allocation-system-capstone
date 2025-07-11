# test_admin_views.py
import pytest
from unittest.mock import patch
from app import create_app, db
from datetime import datetime
from app.models import User, Role, UserRole, Course, TAApplication, TARequest, TAAssignment, TAReview


# ============ Dashboard ============
def test_admin_dashboard(client, sample_users):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    response = client.get('/admin/')
    assert response.status_code == 200
    assert b'Dashboard' in response.data

# ============ User Accounts ============
def test_admin_user_accounts(client, sample_users):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)
    response = client.get('/admin/user-accounts')
    assert response.status_code == 200
    assert sample_users['student'].firstname.encode() in response.data


def test_create_user_post(client, sample_users):
    admin = sample_users['admin']
    
    # Log in as admin
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    # Submit form data with correct role id
    response = client.post('/admin/create', data={
        'firstname': 'Jane',
        'lastname': 'Doe',
        'email': 'jane@example.com',
        'confirm_email': 'jane@example.com',
        'password': 'Password123!',
        'confirm_password': 'Password123!',
        'role': '1',
        'student_number': '87654321',
        'student_program': 'Computer Science',
        'student_year': '3',
    }, follow_redirects=True)

    assert response.status_code == 200
    # assert b"User 'Jane Doe' created successfully." in response.data

    from app.models import User
    created_user = User.query.filter_by(email='jane@example.com').first()
    assert created_user is not None
    assert created_user.firstname == 'Jane'
    assert created_user.lastname == 'Doe'


def test_create_user_get(client, sample_users):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    response = client.get('/admin/create')
    assert response.status_code == 200
    assert b'Create User' in response.data

def test_deactivate_user(client, sample_users):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)
    user_id = sample_users['student'].id
    response = client.post(f'/admin/deactivate/{user_id}')
    assert response.status_code == 200
    user = User.query.get(user_id)
    assert user is not None
    assert user.active is False

def test_activate_user(client, sample_users):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)
    user_id = sample_users['student'].id
    # First deactivate user to test activation
    client.post(f'/admin/deactivate/{user_id}')
    response = client.post(f'/admin/activate/{user_id}')
    assert response.status_code == 200
    user = User.query.get(user_id)
    assert user is not None
    assert user.active is True


def test_user_profile_view(client, sample_users):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)
    student = sample_users['student']
    response = client.get(f'/admin/user-account/{student.id}/student')
    assert response.status_code == 200
    assert b'\'s Profile' in response.data
    assert str(datetime.now().year).encode() in response.data


# ============ Courses ============
def test_admin_courses(client, sample_users, sample_course):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)
    response = client.get('/admin/courses/')
    assert response.status_code == 200
    assert sample_course.course_code.encode() in response.data


@patch('app.backend.blueprints.admin.services.get_courses')
def test_admin_courses_empty_search(mock_get_courses, client):
    """Test courses page with empty search results"""
    client.post('/login', data={
        'email': 'jkl@gmail.com',
        'password': 'dummyhash4'
    }, follow_redirects=True)

    mock_get_courses.return_value = []
    response = client.get('/admin/courses/?query=NONEXISTENT')
    assert response.status_code == 200
    # Should handle empty search results gracefully


def test_remove_courses(
    client,
    sample_users,
    sample_course,
    sample_ta_request,
    sample_ta_application,
    sample_ta_assignment
):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)
    course_id = sample_course.id
    response = client.post(f'/admin/remove-courses/{course_id}')
    assert response.status_code == 200
    removed_course = Course.query.get(course_id)
    assert removed_course.is_active is False
    assert TARequest.query.filter_by(course_id=course_id).first().is_active is False
    assert TAApplication.query.filter_by(course_id=course_id).first().is_active is False
    assert TAAssignment.query.filter_by(course_id=course_id).first().is_active is False



# ============ Applications ============
def test_admin_applications(client, sample_users, sample_course):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)
    # Create a TAApplication for the test
    ta_app = TAApplication(
        student_id=sample_users['student'].id,
        course_id=sample_course.id,
        status="Pending",
        is_active=True
    )
    db.session.add(ta_app)
    db.session.commit()
    response = client.get('/admin/applications')
    assert response.status_code == 200
    assert sample_course.course_code.encode() in response.data


def test_remove_applications(client, sample_users, sample_course):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)
    ta_app = TAApplication(
        student_id=sample_users['student'].id,
        course_id=sample_course.id,
        status="Pending",
        is_active=True
    )
    db.session.add(ta_app)
    db.session.commit()
    app_id = ta_app.id
    response = client.post(f'/admin/remove-apps/{app_id}')
    assert response.status_code == 200
    removed_app = TAApplication.query.get(app_id)
    assert removed_app.is_active is False

# ============ Requests ============
def test_admin_requests(client, sample_users, sample_course):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)
    # Create TARequest for test
    ta_req = TARequest(
        instructor_id=sample_course.instructor_id,
        course_id=sample_course.id,
        status="Pending",
        is_active=True
    )
    db.session.add(ta_req)
    db.session.commit()
    response = client.get('/admin/requests')
    assert response.status_code == 200
    assert sample_course.course_code.encode() in response.data
    assert sample_users['instructor'].firstname.encode() in response.data

def test_remove_requests(client, sample_users, sample_course):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)
    ta_req = TARequest(
        instructor_id=sample_course.instructor_id,
        course_id=sample_course.id,
        status="Pending",
        is_active=True
    )
    db.session.add(ta_req)
    db.session.commit()
    req_id = ta_req.id
    response = client.post(f'/admin/remove-requests/{req_id}')
    assert response.status_code == 200
    removed_request = TARequest.query.get(req_id)
    assert removed_request.is_active is False

# ============ Assignments ============
def test_admin_assignments(client, sample_users, sample_course):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)
    ta_assign = TAAssignment(
        student_id=sample_users['student'].id,
        course_id=sample_course.id,
        scheduler_id=sample_users['coordinator'].id,
        admin_id=sample_users['admin'].id,
        staff_email=sample_users['instructor'].email,
        assignment_start_date=datetime(2023, 1, 1).date(),
        assignment_end_date=datetime(2023, 1, 31).date(),
        is_active=True,
        status="Pending",
    )
    db.session.add(ta_assign)
    db.session.commit()
    response = client.get('/admin/assignments')
    assert response.status_code == 200
    assert sample_users['student'].firstname.encode() in response.data
    assert sample_course.course_code.encode() in response.data


def test_remove_assignments(client, sample_users, sample_course):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)
    ta_assign = TAAssignment(
        student_id=sample_users['student'].id,
        course_id=sample_course.id,
        scheduler_id=sample_users['coordinator'].id,
        admin_id=sample_users['admin'].id,
        staff_email=sample_users['instructor'].email,
        assignment_start_date=datetime(2023, 1, 1).date(),
        assignment_end_date=datetime(2023, 1, 31).date(),
        is_active=True,
        status="Pending",
    )
    db.session.add(ta_assign)
    db.session.commit()
    assign_id = ta_assign.id
    response = client.post(f'/admin/remove-assignments/{assign_id}')
    assert response.status_code == 200
    removed_assignment = TAAssignment.query.get(assign_id)
    assert removed_assignment.is_active is False


# ============ Reviews ============
def test_admin_reviews(client, sample_users, sample_ta_review):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)
    response = client.get('/admin/reviews')
    assert response.status_code == 200
    assert sample_users['student'].firstname.encode() in response.data or b'Review' in response.data


def test_remove_reviews(client, sample_users, sample_ta_review):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    response = client.post(f'/admin/remove-reviews/{sample_ta_review.id}')
    assert response.status_code == 200

    removed_review = db.session.query(TAReview).filter_by(id=sample_ta_review.id).first()
    assert removed_review.is_active is False