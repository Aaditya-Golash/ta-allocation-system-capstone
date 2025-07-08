import pytest
import secrets
from flask_security import verify_password, hash_password
from flask_login import login_user
from app.models import User
from app.extensions import security
from app import db
from app.models import UserRole

@pytest.fixture
def sample_roles(app):
    # Ensure roles exist
    for role_name in ("student", "instructor"):
        security.datastore.find_or_create_role(role_name)
    db.session.commit()

@pytest.fixture(autouse=True)
def ensure_admin_logged_in(app):
    """Log in the seeded scheduler user for all /admin routes."""
    user = security.datastore.find_user(email="sched@example.com")
    if not user:
        user = User(
            firstname="Scheduler",
            lastname="One",
            email="sched@example.com",
            password=hash_password("pass"),
            fs_uniquifier="testscheduler",
            active=True
        )
        user.roles.append(security.datastore.find_or_create_role("scheduler"))
        db.session.add(user)
        db.session.commit()
    with app.test_request_context():
        login_user(user)
    yield

def test_create_user_page_get(client):
    res = client.get('/admin/create')
    assert res.status_code == 200
    assert b'Create User' in res.data

def test_create_user_success(client, sample_roles):
    res = client.post('/admin/create', data={
        'firstname': 'John',
        'lastname': 'Doe',
        'email': 'john@example.com',
        'confirm_email': 'john@example.com',
        'password': 'Password123!',
        'confirm_password': 'Password123!',
        'role': '1',
        'student_number': '12345678',
        'student_program': 'Computer Science',
        'student_year': '2',
        'submit': True
    }, follow_redirects=True)
    assert res.status_code == 200

    user = User.query.filter_by(email='john@example.com').first()
    assert user is not None
    assert user.firstname == 'John'
    assert user.student_program == 'Computer Science'
    assert verify_password('Password123!', user.password)

def test_create_user_duplicate_email(client, sample_roles):
    # seed existing user
    existing = User(
        firstname='Jane',
        lastname='Doe',
        email='jane@example.com',
        password=hash_password('pw'),
        fs_uniquifier=secrets.token_hex(32),
        active=True
    )
    db.session.add(existing)
    db.session.commit()

    res = client.post('/admin/create', data={
        'firstname': 'Jane',
        'lastname': 'Smith',
        'email': 'jane@example.com',
        'confirm_email': 'jane@example.com',
        'password': 'Password123!',
        'confirm_password': 'Password123!',
        'role': '2',
        'submit': True
    }, follow_redirects=True)
    assert b"That email is already in use." in res.data

def test_edit_user_get(client, sample_roles):
    # seed user
    user = User(
        firstname='Sam',
        lastname='Smith',
        email='samsmith@example.com',
        password=hash_password('pw'),
        student_number='321321',
        student_program='Mathematics',
        student_year=1,
        fs_uniquifier=secrets.token_hex(32),
        active=True
    )
    db.session.add(user)
    db.session.flush()
    db.session.add(UserRole(user_id=user.id, role_id=1))
    db.session.commit()

    res = client.get(f'/admin/user/{user.id}/edit')
    assert res.status_code == 200
    assert b'Sam' in res.data
    assert b'Smith' in res.data

def test_edit_user_post(client, sample_roles):
    # seed user
    user = User(
        firstname='Kilo',
        lastname='Meter',
        email='kilometer2@example.com',
        password=hash_password('old'),
        student_number='00000000',
        student_program='Physics',
        student_year=1,
        fs_uniquifier=secrets.token_hex(32),
        active=True
    )
    db.session.add(user)
    db.session.flush()
    db.session.add(UserRole(user_id=user.id, role_id=1))
    db.session.commit()

    res = client.post(f'/admin/user/{user.id}/edit', data={
        'firstname': 'Emily',
        'lastname': 'Abbott',
        'email': 'emilyabbott@example.com',
        'confirm_email': 'emilyabbott@example.com',
        'password': 'NewPassword123!',
        'confirm_password': 'NewPassword123!',
        'role': '1',
        'student_number': '99999999',
        'student_program': 'Statistics',
        'student_year': '3',
        'submit': True
    }, follow_redirects=True)
    assert res.status_code == 200

    updated = User.query.get(user.id)
    assert updated.firstname == 'Emily'
    assert updated.student_program == 'Statistics'
    assert verify_password('NewPassword123!', updated.password)