# test_admin_create_edit_routes.py
import pytest
import secrets
from app.models import User, UserRole, Role
from flask_security import verify_password

from app import db


def test_create_user_page_get(client, sample_users):
    """Test that the create user page loads with proper form elements"""
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    res = client.get('/admin/create')
    assert res.status_code == 200
    
    # Verify page contains expected elements
    assert b'Create User' in res.data
    assert b'firstname' in res.data or b'First Name' in res.data
    assert b'lastname' in res.data or b'Last Name' in res.data
    assert b'email' in res.data or b'Email' in res.data
    assert b'password' in res.data or b'Password' in res.data
    assert b'role' in res.data or b'Role' in res.data
    
    # Verify form submission button exists
    assert b'submit' in res.data or b'Submit' in res.data or b'Create' in res.data

def test_create_user_success(client, sample_users):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    res = client.post('/admin/create', data={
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

    assert res.status_code == 200
    user = User.query.filter_by(email='john@example.com').first()
    assert user is not None
    assert user.firstname == 'John'
    assert user.student_program == 'Computer Science'
    assert verify_password('Password123!', user.password)

def test_create_user_duplicate_email(client, sample_users):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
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

def test_edit_user_get(client, sample_users):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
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

def test_edit_user_post(client, sample_users):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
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
        'roles-0-role': '1',
        'student_number': '00000000',
        'student_program': 'Statistics',
        'student_year': '3',
        'submit': True
    }, follow_redirects=True)

    assert res.status_code == 200
    updated = db.session.get(User, user.id)
    assert updated.firstname == 'Emily'
    assert updated.student_program == 'Statistics'

    # Password should remain unchanged when not provided in edit form
    assert updated.password == 'oldhash'




def test_create_user_invalid_email_format(client, sample_roles, sample_users):
    """Test creating user with invalid email format"""
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    res = client.post('/admin/create', data={
        'firstname': 'John',
        'lastname': 'Doe',
        'email': 'invalid-email-format',
        'confirm_email': 'invalid-email-format',
        'password': 'Password123!',
        'confirm_password': 'Password123!',
        'roles-0-role': '1',
        'submit': True
    }, follow_redirects=True)

    assert res.status_code == 200
    
    # Validate email format error message is shown
    response_data = res.get_data(as_text=True)
    assert ('email' in response_data.lower() and 
            ('invalid' in response_data.lower() or 'format' in response_data.lower() or 
             'error' in response_data.lower()))
 
    # Verify user was not created due to invalid email
    user = User.query.filter_by(email='invalid-email-format').first()
    assert user is None


def test_create_user_weak_password(client, sample_roles, sample_users):
    """Test creating user with weak password"""
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    res = client.post('/admin/create', data={
        'firstname': 'John',
        'lastname': 'Doe',
        'email': 'john.weak@example.com',
        'confirm_email': 'john.weak@example.com',
        'password': '123', 
        'confirm_password': '123',
        'roles-0-role': '1',
        'submit': True
    }, follow_redirects=True)

    assert res.status_code == 200
    user = User.query.filter_by(email='john.weak@example.com').first()
    assert user is None


def test_create_user_password_mismatch(client, sample_roles, sample_users):
    """Test creating user with mismatched password confirmation"""
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    res = client.post('/admin/create', data={
        'firstname': 'John',
        'lastname': 'Doe',
        'email': 'john.mismatch@example.com',
        'confirm_email': 'john.mismatch@example.com',
        'password': 'Password123!',
        'confirm_password': 'DifferentPassword123!',
        'roles-0-role': '1',
        'submit': True
    }, follow_redirects=True)

    assert res.status_code == 200
    user = User.query.filter_by(email='john.mismatch@example.com').first()
    assert user is None


def test_create_user_email_mismatch(client, sample_roles, sample_users):
    """Test creating user with mismatched email confirmation"""
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    res = client.post('/admin/create', data={
        'firstname': 'John',
        'lastname': 'Doe',
        'email': 'john@example.com',
        'confirm_email': 'different@example.com',
        'password': 'Password123!',
        'confirm_password': 'Password123!',
        'roles-0-role': '1',
        'submit': True
    }, follow_redirects=True)

    assert res.status_code == 200
    user = User.query.filter_by(email='john@example.com').first()
    assert user is None
    

def test_edit_user_promote(client, sample_users):
    admin = sample_users['admin']
    user = sample_users['student']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    roles = UserRole.query.filter_by(user_id=user.id).all()
    assert len(roles) == 1 # only role "student"

    res = client.post(f'/admin/user/{user.id}/edit', data={
        'firstname': 'Emily',
        'lastname': 'Abbott',
        'email': 'emilyabbott@example.com',
        'confirm_email': 'emilyabbott@example.com',
        'roles-0-role': '1',
        'roles-1-role': '2', # add instructor role
        'roles-2-role': '3', # add scheduler role
        'student_number': '00000000',
        'student_program': 'Statistics',
        'student_year': '3',
        'submit': True
    }, follow_redirects=True)

    assert res.status_code == 200
    roles = UserRole.query.filter_by(user_id=user.id).all()
    role_names = []
    for role in roles:
        role_name = Role.query.filter_by(id=role.role_id).first().name
        role_names.append(role_name)
    assert len(roles) == 3
    assert "student" in role_names
    assert "instructor" in role_names
    assert "scheduler" in role_names


def test_edit_user_demote(client, sample_users):
    admin = sample_users['admin']
    user = sample_users['instructor']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    res = client.post(f'/admin/user/{user.id}/edit', data={
        'firstname': 'ABC',
        'lastname': 'DEF',
        'email': 'abcdef@example.com',
        'confirm_email': 'abcdef@example.com',
        'roles-0-role': '2',
        'roles-1-role': '3', # has scheduler role as well
        'student_number': '',
        'student_program': '',
        'student_year': '',
        'submit': True
    }, follow_redirects=True)

    assert res.status_code == 200
    roles = UserRole.query.filter_by(user_id=user.id).all()
    role_names = []
    for role in roles:
        role_name = Role.query.filter_by(id=role.role_id).first().name
        role_names.append(role_name)
    assert len(roles) == 2
    assert "instructor" in role_names
    assert "scheduler" in role_names

    res = client.post(f'/admin/user/{user.id}/edit', data={
        'firstname': 'Emily',
        'lastname': 'Abbott',
        'email': 'emilyabbott@example.com',
        'confirm_email': 'emilyabbott@example.com',
        'roles-0-role': '2', # Demote to instructor
        'student_number': '',
        'student_program': '',
        'student_year': '',
        'submit': True
    }, follow_redirects=True)

    roles = UserRole.query.filter_by(user_id=user.id).all()
    role_names = []
    for role in roles:
        role_name = Role.query.filter_by(id=role.role_id).first().name
        role_names.append(role_name)
    assert len(roles) == 1
    assert "instructor" in role_names


def test_create_user_empty_required_fields(client, sample_roles, sample_users):
    """Test creating user with empty required fields"""
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    res = client.post('/admin/create', data={
        'firstname': '',  
        'lastname': '',   
        'email': 'test@example.com',
        'confirm_email': 'test@example.com',
        'password': 'Password123!',
        'confirm_password': 'Password123!',
        'role': '1',
        'submit': True
    }, follow_redirects=True)

    assert res.status_code == 200
    user = User.query.filter_by(email='test@example.com').first()
    assert user is None


def test_create_user_extremely_long_names(client, sample_roles, sample_users):
    """Test creating user with extremely long names"""
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    long_name = 'a' * 150  # Exceeds typical varchar limits
    res = client.post('/admin/create', data={
        'firstname': long_name,
        'lastname': long_name,
        'email': 'long.name@example.com',
        'confirm_email': 'long.name@example.com',
        'password': 'Password123!',
        'confirm_password': 'Password123!',
        'roles-0-role': '1',
        'submit': True
    }, follow_redirects=True)

    assert res.status_code == 200
    
    response_data = res.get_data(as_text=True)
    user = User.query.filter_by(email='long.name@example.com').first()
    
    # System should handle extremely long names appropriately
    if user is None:
        # If rejected, must show validation error about length
        assert any(word in response_data.lower() for word in [
            'long', 'length', 'invalid', 'limit', 'character', 'maximum'
        ]), "Should show validation error for excessively long names"
        assert not any(phrase in response_data for phrase in [
            "created successfully", "saved successfully"
        ]), "Should not show success message for invalid data"
    else:
        # If created, names should be truncated to reasonable length
        assert len(user.firstname) <= 100, f"First name too long: {len(user.firstname)} characters"
        assert len(user.lastname) <= 100, f"Last name too long: {len(user.lastname)} characters"
        assert user.firstname == long_name[:100] or len(user.firstname) < len(long_name)
        assert user.lastname == long_name[:100] or len(user.lastname) < len(long_name)
        assert any(phrase in response_data for phrase in [
            "created successfully", "saved successfully", "User created"
        ]), "Should show success message for valid user creation"


def test_create_user_invalid_student_number(client, sample_roles, sample_users):
    """Test creating student with invalid student number format"""
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    res = client.post('/admin/create', data={
        'firstname': 'John',
        'lastname': 'Invalid',
        'email': 'john.invalid@example.com',
        'confirm_email': 'john.invalid@example.com',
        'password': 'Password123!',
        'confirm_password': 'Password123!',
        'roles-0-role': '1',
        'student_number': '12345',  # Too short
        'student_program': 'Computer Science',
        'student_year': '3',
        'submit': True
    }, follow_redirects=True)

    assert res.status_code == 200
    user = User.query.filter_by(email='john.invalid@example.com').first()
    assert user is None


def test_create_user_invalid_role(client, sample_roles, sample_users):
    """Test creating user with invalid role"""
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    res = client.post('/admin/create', data={
        'firstname': 'John',
        'lastname': 'Invalid',
        'email': 'john.invalid@example.com',
        'confirm_email': 'john.invalid@example.com',
        'password': 'Password123!',
        'confirm_password': 'Password123!',
        'roles-0-role': '999',  # Invalid role ID
        'submit': True
    }, follow_redirects=True)

    assert res.status_code == 200
    user = User.query.filter_by(email='john.invalid@example.com').first()
    assert user is None


def test_edit_nonexistent_user(client, sample_roles, sample_users):
    """Test editing a user that doesn't exist"""
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    res = client.get('/admin/user/99999/edit')  # Non-existent user ID
    assert res.status_code == 404


def test_edit_user_to_duplicate_email(client, sample_roles, sample_users):
    """Test editing user to have duplicate email"""
    admin = sample_users['admin']
    existing_user = sample_users['student']
    user_to_edit = User(
        firstname='Edit',
        lastname='User',
        email='edit.user@example.com',
        password='oldhash',
        fs_uniquifier=secrets.token_hex(32)
    )
    db.session.add(user_to_edit)
    db.session.flush()
    db.session.add(UserRole(user_id=user_to_edit.id, role_id=1))
    db.session.commit()

    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    res = client.post(f'/admin/user/{user_to_edit.id}/edit', data={
        'firstname': 'Edit',
        'lastname': 'User',
        'email': existing_user.email,  # Duplicate email
        'confirm_email': existing_user.email,
        'roles-0-role': '1',
        'submit': True
    }, follow_redirects=True)

    assert res.status_code == 200
    # User should not be updated with duplicate email
    updated_user = User.query.get(user_to_edit.id)
    assert updated_user.email == 'edit.user@example.com'  # Original email unchanged


def test_create_user_sql_injection_attempt(client, sample_roles, sample_users):
    """Test creating user with SQL injection attempt"""
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    res = client.post('/admin/create', data={
        'firstname': "'; DROP TABLE users; --",
        'lastname': "'; DROP TABLE users; --",
        'email': 'sql.injection@example.com',
        'confirm_email': 'sql.injection@example.com',
        'password': 'Password123!',
        'confirm_password': 'Password123!',
        'roles-0-role': '1',
        'submit': True
    }, follow_redirects=True)

    assert res.status_code == 200
    user = User.query.filter_by(email='sql.injection@example.com').first()
    # System should handle SQL injection attempts safely
    if user:
        # If created, the injection should be escaped/stored as literal text
        assert user.firstname == "'; DROP TABLE users; --"
        assert user.lastname == "'; DROP TABLE users; --"
    else:
        # If rejected, should show validation error
        response_data = res.get_data(as_text=True)
        assert any(word in response_data.lower() for word in [
            'invalid', 'error', 'not allowed', 'forbidden'
        ])


def test_create_user_xss_prevention(client, sample_roles, sample_users):
    """Test creating user with XSS attempt"""
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    res = client.post('/admin/create', data={
        'firstname': '<script>alert("XSS")</script>',
        'lastname': '<img src="x" onerror="alert(\'XSS\')">',
        'email': 'xss.test@example.com',
        'confirm_email': 'xss.test@example.com',
        'password': 'Password123!',
        'confirm_password': 'Password123!',
        'roles-0-role': '1',
        'submit': True
    }, follow_redirects=True)

    assert res.status_code == 200
    user = User.query.filter_by(email='xss.test@example.com').first()
    # System should handle XSS attempts safely
    if user:
        # If created, the XSS should be escaped/stored as literal text
        assert user.firstname == '<script>alert("XSS")</script>'
        assert user.lastname == '<img src="x" onerror="alert(\'XSS\')">'
    else:
        # If rejected, should show validation error
        response_data = res.get_data(as_text=True)
        assert any(word in response_data.lower() for word in [
            'invalid', 'error', 'not allowed', 'forbidden'
        ])


def test_create_user_invalid_student_year(client, sample_roles, sample_users):
    """Test creating student with invalid year values"""
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    res = client.post('/admin/create', data={
        'firstname': 'John',
        'lastname': 'Invalid',
        'email': 'john.invalid@example.com',
        'confirm_email': 'john.invalid@example.com',
        'password': 'Password123!',
        'confirm_password': 'Password123!',
        'roles-0-role': '1',
        'student_number': '12345678',
        'student_program': 'Computer Science',
        'student_year': 'invalid',  # Non-numeric year
        'submit': True
    }, follow_redirects=True)

    assert res.status_code == 200
    user = User.query.filter_by(email='john.invalid@example.com').first()
    assert user is None


def test_create_user_boundary_student_year(client, sample_roles, sample_users):
    """Test creating student with boundary year values"""
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    # Test with year 0
    res = client.post('/admin/create', data={
        'firstname': 'John',
        'lastname': 'Zero',
        'email': 'john.zero@example.com',
        'confirm_email': 'john.zero@example.com',
        'password': 'Password123!',
        'confirm_password': 'Password123!',
        'roles-0-role': '1',
        'student_number': '12345678',
        'student_program': 'Computer Science',
        'student_year': '0',
        'submit': True
    }, follow_redirects=True)

    assert res.status_code == 200
    
    # Verify year 0 handling
    user_zero = User.query.filter_by(email='john.zero@example.com').first()
    response_data = res.get_data(as_text=True)
    
    if user_zero:
        # Year 0 should either be stored as 0 or converted to null/default
        assert user_zero.student_year == 0 or user_zero.student_year is None
    else:
        # If rejected, should show validation error about year
        assert ('year' in response_data.lower() or 
                'invalid' in response_data.lower() or
                'must be' in response_data.lower())
    
    # Test with very high year
    res = client.post('/admin/create', data={
        'firstname': 'John',
        'lastname': 'High',
        'email': 'john.high@example.com',
        'confirm_email': 'john.high@example.com',
        'password': 'Password123!',
        'confirm_password': 'Password123!',
        'roles-0-role': '1',
        'student_number': '87654321',
        'student_program': 'Computer Science',
        'student_year': '99',
        'submit': True
    }, follow_redirects=True)

    assert res.status_code == 200
    
    # Verify high year handling
    user_high = User.query.filter_by(email='john.high@example.com').first()
    response_data = res.get_data(as_text=True)
    
    if user_high:
        # High year should be either stored or capped at reasonable limit
        assert user_high.student_year == 99 or user_high.student_year <= 10
    else:
        # If rejected, should show validation error about year range
        assert ('year' in response_data.lower() or 
                'invalid' in response_data.lower() or
                'range' in response_data.lower())


def test_edit_user_student_role_with_data(client, sample_users):
    admin = sample_users['admin']
    user = sample_users['student']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    res = client.post(f'/admin/user/{user.id}/edit', data={
        'firstname': 'StudentData',
        'lastname': 'User',
        'email': 'studentdata@example.com',
        'confirm_email': 'studentdata@example.com',
        'roles-0-role': '1',
        'student_number': '12345678',
        'student_program': 'Mathematics',
        'student_year': '2',
        'submit': True
    }, follow_redirects=True)

    assert res.status_code == 200

    updated_user = User.query.get(user.id)
    assert updated_user.firstname == 'StudentData'
    assert updated_user.student_program == 'Mathematics'
    assert updated_user.student_year == 2
    roles = [ur.role_id for ur in UserRole.query.filter_by(user_id=user.id).all()]
    assert 1 in roles

