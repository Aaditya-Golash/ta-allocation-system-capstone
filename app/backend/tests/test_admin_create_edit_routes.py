# test_admin_create_edit_routes.py
import pytest
import secrets
from app.models import User, UserRole, Role
from flask_security import verify_password
from app import db

def test_create_user_page_get(client):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    res = client.get('/admin/create')
    assert res.status_code == 200
    assert b'Create User' in res.data

def test_create_user_success(client, sample_roles):
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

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
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    user = User(
        firstname='Jane',
        lastname='Doe',
        email='jane@example.com',
        password='hashed',
        fs_uniquifier=secrets.token_hex(32)
    )
    db.session.add(user)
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
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    user = User(
        firstname='Sam',
        lastname='Smith',
        email='samsmith@example.com',
        password='hashed',
        student_number='321321',
        student_program='Mathematics',
        student_year=1,
        fs_uniquifier=secrets.token_hex(32)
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
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    user = User(
        firstname='Kilo',
        lastname='Meter',
        email='kilometer2@example.com',
        password='oldhash',
        student_number='00000000',
        student_program='Physics',
        student_year=1,
        fs_uniquifier=secrets.token_hex(32)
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
    updated = db.session.get(User, user.id)
    assert updated.firstname == 'Emily'
    assert updated.student_program == 'Statistics'
    assert verify_password('NewPassword123!', updated.password)