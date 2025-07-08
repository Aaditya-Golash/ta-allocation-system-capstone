# app/backend/tests/test_admin_views.py

import pytest
from unittest.mock import patch
from flask_security import hash_password
from flask_login import login_user
from app import db
from app.models import User
from app.extensions import security

@pytest.fixture(autouse=True)
def ensure_admin_logged_in(app):
    """Ensure our seeded scheduler/admin is present and logged in."""
    user = security.datastore.find_user(email="sched@example.com")
    if not user:
        user = User(
            firstname="Scheduler",
            lastname="One",
            email="sched@example.com",
            password=hash_password("pass"),
            fs_uniquifier="testscheduler",
            active=True,
        )
        user.roles.append(security.datastore.find_or_create_role("scheduler"))
        db.session.add(user)
        db.session.commit()
    with app.test_request_context():
        login_user(user)
    yield

def test_admin_dashboard(client):
    resp = client.get("/admin/")
    assert resp.status_code == 200
    assert b"Dashboard" in resp.data

@patch("app.backend.blueprints.admin.admin.get_users")
def test_admin_user_accounts(mock_get_users, client):
    mock_get_users.return_value = [{"id": 1, "firstname": "John"}]
    resp = client.get("/admin/user-accounts")
    assert resp.status_code == 200
    assert b"John" in resp.data

@patch("app.backend.blueprints.admin.forms.CreateUserForm")
@patch("app.backend.blueprints.admin.admin.create_new_user")
def test_create_user_post(mock_create_user, mock_form_cls, client):
    mock_form = mock_form_cls.return_value
    mock_form.validate_on_submit.return_value = True
    mock_form.firstname.data = "Jane"
    mock_form.lastname.data = "Doe"
    mock_form.email.data = "jane@example.com"
    mock_form.password.data = "password"

    mock_user = mock_create_user.return_value
    mock_user.firstname = "Jane"
    mock_user.lastname = "Doe"

    resp = client.post("/admin/create", data={}, follow_redirects=True)
    assert resp.status_code == 200
    assert b"User" in resp.data

def test_create_user_get(client):
    resp = client.get("/admin/create")
    assert resp.status_code == 200
    assert b"Create" in resp.data

@patch("app.backend.blueprints.admin.services.deactivate_user_account")
def test_deactivate_user(mock_deactivate, client):
    mock_deactivate.return_value = []
    resp = client.post("/admin/deactivate/1")
    assert resp.status_code == 200

@patch("app.backend.blueprints.admin.services.activate_user_account")
def test_activate_user(mock_activate, client):
    mock_activate.return_value = []
    resp = client.post("/admin/activate/1")
    assert resp.status_code == 200

@patch("app.backend.blueprints.admin.services.get_courses")
def test_admin_courses(mock_get_courses, client):
    mock_get_courses.return_value = [{"id": 1, "title": "COSC101"}]
    resp = client.get("/admin/courses/")
    assert resp.status_code == 200
    assert b"COSC101" in resp.data

@patch("app.backend.blueprints.admin.services.remove_courses_info")
def test_remove_courses(mock_remove, client):
    mock_remove.return_value = []
    resp = client.post("/admin/remove-courses/1")
    assert resp.status_code == 200

@patch("app.backend.blueprints.admin.services.get_applications")
def test_admin_applications(mock_get_apps, client):
    mock_get_apps.return_value = [{"id": 1, "title": "COSC101"}]
    resp = client.get("/admin/applications")
    assert resp.status_code == 200
    assert b"COSC101" in resp.data

@patch("app.backend.blueprints.admin.services.remove_applications_info")
def test_remove_applications(mock_remove_apps, client):
    mock_remove_apps.return_value = []
    resp = client.post("/admin/remove-apps/1")
    assert resp.status_code == 200

@patch("app.backend.blueprints.admin.admin.get_requests")
def test_admin_requests(mock_get_requests, client):
    mock_get_requests.return_value = [{
        "id": 1,
        "instructor_name": "Ramon Lawrence",
        "course_code": "COSC101",
        "title": "Intro to Programming",
        "section": "001",
        "is_active": 1
    }]
    resp = client.get("/admin/requests")
    assert resp.status_code == 200
    assert b"Ramon Lawrence" in resp.data
    assert b"COSC101" in resp.data
    assert b"Intro to Programming" in resp.data

@patch("app.backend.blueprints.admin.services.remove_requests_info")
def test_remove_requests(mock_remove_requests, client):
    mock_remove_requests.return_value = []
    resp = client.post("/admin/remove-requests/1")
    assert resp.status_code == 200

@patch("app.backend.blueprints.admin.admin.get_assignments")
def test_admin_assignments(mock_get_assignments, client):
    mock_get_assignments.return_value = [{
        "id": 1,
        "student_name": "Alice",
        "course_code": "COSC101",
        "title": "Intro to Programming",
        "section": "001",
        "is_active": 1
    }]
    resp = client.get("/admin/assignments")
    assert resp.status_code == 200
    assert b"Alice" in resp.data
    assert b"COSC101" in resp.data
    assert b"Intro to Programming" in resp.data

@patch("app.backend.blueprints.admin.services.remove_assignments_info")
def test_remove_assignments(mock_remove_assignments, client):
    mock_remove_assignments.return_value = []
    resp = client.post("/admin/remove-assignments/1")
    assert resp.status_code == 200

@patch("app.backend.blueprints.admin.admin.get_reviews")
def test_admin_reviews(mock_get_reviews, client):
    mock_get_reviews.return_value = [{
        "id": 1,
        "student_name": "Alice Smith",
        "instructor_name": "Ramon Lawrence",
        "course_code": "COSC101",
        "title": "Intro to Programming",
        "is_active": 1
    }]
    resp = client.get("/admin/reviews")
    assert resp.status_code == 200
    assert b"Alice Smith" in resp.data

@patch("app.backend.blueprints.admin.services.remove_reviews_info")
def test_remove_reviews(mock_remove_reviews, client):
    mock_remove_reviews.return_value = []
    resp = client.post("/admin/remove-reviews/1")
    assert resp.status_code == 200