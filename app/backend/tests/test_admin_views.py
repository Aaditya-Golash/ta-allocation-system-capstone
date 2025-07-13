# test_admin_views.py
import pytest
from unittest.mock import patch
from app import create_app, db
from datetime import datetime
from app.models import User, Role, UserRole


@pytest.fixture
def app():
    app = create_app({
        "TESTING": True,
        "WTF_CSRF_ENABLED": False,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"
    })
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    with app.app_context():
        return app.test_client()

@pytest.fixture
def test_user_with_roles(client):
    user = User(email='testuser@example.com', firstname='Test', lastname='User', password_hash='hashed_password')
    db.session.add(user)
    db.session.flush()

    role1 = Role(role_name='Admin')
    role2 = Role(role_name='Instructor')
    db.session.add_all([role1, role2])
    db.session.flush()

    user_role1 = UserRole(user_id=user.id, role_id=role1.id)
    user_role2 = UserRole(user_id=user.id, role_id=role2.id)
    db.session.add_all([user_role1, user_role2])

    db.session.commit()
    return user


# ============ Dashboard ============
def test_admin_dashboard(client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    response = client.get('/admin/')
    assert response.status_code == 200
    assert b'Dashboard' in response.data

# ============ User Accounts ============
@patch('app.backend.blueprints.admin.admin.get_users')
def test_admin_user_accounts(mock_get_users, client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_get_users.return_value = [{'id': 1, 'firstname': 'John'}]
    response = client.get('/admin/user-accounts')
    assert response.status_code == 200
    assert b'John' in response.data

@patch('app.backend.blueprints.admin.admin.create_new_user')
@patch('app.backend.blueprints.admin.forms.CreateUserForm')
def test_create_user_post(mock_create_user, mock_form_cls, client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_form = mock_form_cls.return_value
    mock_form.validate_on_submit.return_value = True
    mock_form.firstname.data = 'Jane'
    mock_form.lastname.data = 'Doe'
    mock_form.email.data = 'jane@example.com'
    mock_form.password.data = 'password'

    mock_user = mock_create_user.return_value
    mock_user.firstname = 'Jane'
    mock_user.lastname = 'Doe'

    response = client.post('/admin/create', data={}, follow_redirects=True)
    assert response.status_code == 200
    assert b"User" in response.data

def test_create_user_get(client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    response = client.get('/admin/create')
    assert response.status_code == 200
    assert b'Create' in response.data

@patch('app.backend.blueprints.admin.services.deactivate_user_account')
def test_deactivate_user(mock_deactivate, client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_deactivate.return_value = []
    response = client.post('/admin/deactivate/1')
    assert response.status_code == 200

@patch('app.backend.blueprints.admin.services.activate_user_account')
def test_activate_user(mock_activate, client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_activate.return_value = []
    response = client.post('/admin/activate/1')
    assert response.status_code == 200


def test_user_profile_view(client, test_user_with_roles):
    user = test_user_with_roles
    assert User.query.get(user.id) is not None
    response = client.get(f'/admin/user-account/{user.id}')

    assert response.status_code == 200
    assert b'Test User' in response.data
    assert b'Admin' in response.data
    assert b'Instructor' in response.data
    assert str(datetime.now().year).encode() in response.data


# ============ Courses ============
@patch('app.backend.blueprints.admin.services.get_courses')
def test_admin_courses(mock_get_courses, client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_get_courses.return_value = [{'id': 1, 'title': 'COSC101'}]
    response = client.get('/admin/courses/')
    assert response.status_code == 200
    assert b'COSC101' in response.data

@patch('app.backend.blueprints.admin.services.remove_courses_info')
def test_remove_courses(mock_remove, client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_remove.return_value = []
    response = client.post('/admin/remove-courses/1')
    assert response.status_code == 200

# ============ Applications ============
@patch('app.backend.blueprints.admin.services.get_applications')
def test_admin_applications(mock_get_apps, client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_get_apps.return_value = [{'id': 1, 'title': 'COSC101'}]
    response = client.get('/admin/applications')
    assert response.status_code == 200
    assert b'COSC101' in response.data

@patch('app.backend.blueprints.admin.services.remove_applications_info')
def test_remove_applications(mock_remove_apps, client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_remove_apps.return_value = []
    response = client.post('/admin/remove-apps/1')
    assert response.status_code == 200

# ============ Requests ============
@patch('app.backend.blueprints.admin.admin.get_requests')
def test_admin_requests(mock_get_requests, client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_get_requests.return_value = [{
        'id': 1,
        'instructor_name': 'Ramon Lawrence',
        'course_code': 'COSC101',
        'title': 'Intro to Programming',
        'section': '001',
        'is_active': 1
    }]
    response = client.get('/admin/requests')
    assert response.status_code == 200
    assert b'Ramon Lawrence' in response.data
    assert b'COSC101' in response.data
    assert b'Intro to Programming' in response.data

@patch('app.backend.blueprints.admin.services.remove_requests_info')
def test_remove_requests(mock_remove_requests, client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_remove_requests.return_value = []
    response = client.post('/admin/remove-requests/1')
    assert response.status_code == 200

# ============ Assignments ============
@patch('app.backend.blueprints.admin.admin.get_assignments')
def test_admin_assignments(mock_get_assignments, client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_get_assignments.return_value = [{
        'id': 1,
        'student_name': 'Alice',
        'course_code': 'COSC101',
        'title': 'Intro to Programming',
        'section': '001',
        'is_active': 1
    }]
    response = client.get('/admin/assignments')
    assert response.status_code == 200
    assert b'Alice' in response.data
    assert b'COSC101' in response.data
    assert b'Intro to Programming' in response.data

@patch('app.backend.blueprints.admin.services.remove_assignments_info')
def test_remove_assignments(mock_remove_assignments, client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_remove_assignments.return_value = []
    response = client.post('/admin/remove-assignments/1')
    assert response.status_code == 200

# ============ Reviews ============
@patch('app.backend.blueprints.admin.admin.get_reviews')
def test_admin_reviews(mock_get_reviews, client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_get_reviews.return_value = [{
        'id': 1,
        'student_name': 'Alice Smith',
        'instructor_name': 'Ramon Lawrence',
        'student_id': 1,
        'reviewer_id': 1,
        'course_id': 1,
        'course_code': 'COSC101',
        'title': 'Intro to Programming',
        'is_active': 1
    }]
    response = client.get('/admin/reviews')
    assert response.status_code == 200
    assert b'Alice Smith' in response.data

@patch('app.backend.blueprints.admin.services.remove_reviews_info')
def test_remove_reviews(mock_remove_reviews, client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    mock_remove_reviews.return_value = []
    response = client.post('/admin/remove-reviews/1')
    assert response.status_code == 200