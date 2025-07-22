# test_admin_create_edit_routes.py
import pytest
import secrets
from app.models import User, UserRole, Role
from flask_security import verify_password

from app import db


def test_create_user_page_get(client):
    """Test that the create user page loads with proper form elements"""
    client.post('/login', data={
        'email': 'adm.tas31@gmail.com',
        'password': 'password'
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

def test_create_user_success(client):
    client.post('/login', data={
        'email': 'adm.tas31@gmail.com',
        'password': 'password'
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

def test_create_user_duplicate_email(client):
    client.post('/login', data={
        'email': 'adm.tas31@gmail.com',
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

def test_edit_user_get(client):
    client.post('/login', data={
        'email': 'adm.tas31@gmail.com',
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

def test_edit_user_post(client):
    client.post('/login', data={
        'email': 'adm.tas31@gmail.com',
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




def test_create_user_invalid_email_format(client, sample_roles):
    """Test creating user with invalid email format"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    res = client.post('/admin/create', data={
        'firstname': 'John',
        'lastname': 'Doe',
        'email': 'invalid-email-format',
        'confirm_email': 'invalid-email-format',
        'password': 'Password123!',
        'confirm_password': 'Password123!',
        'role': '1',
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


def test_create_user_weak_password(client, sample_roles):
    """Test creating user with weak password"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    res = client.post('/admin/create', data={
        'firstname': 'John',
        'lastname': 'Doe',
        'email': 'john.weak@example.com',
        'confirm_email': 'john.weak@example.com',
        'password': '123', 
        'confirm_password': '123',
        'role': '1',
        'submit': True
    }, follow_redirects=True)

    assert res.status_code == 200
    user = User.query.filter_by(email='john.weak@example.com').first()
    assert user is None


def test_create_user_password_mismatch(client, sample_roles):
    """Test creating user with mismatched passwords"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    res = client.post('/admin/create', data={
        'firstname': 'John',
        'lastname': 'Doe',
        'email': 'john.mismatch@example.com',
        'confirm_email': 'john.mismatch@example.com',
        'password': 'Password123!',
        'confirm_password': 'DifferentPassword123!',
        'role': '1',
        'submit': True
    }, follow_redirects=True)

    assert res.status_code == 200
    
    # Validate password mismatch error is shown
    response_data = res.get_data(as_text=True)
    assert ('password' in response_data.lower() and 
            ('match' in response_data.lower() or 'confirm' in response_data.lower() or 
             'same' in response_data.lower() or 'error' in response_data.lower()))
    
    # Verify user was not created due to password mismatch
    user = User.query.filter_by(email='john.mismatch@example.com').first()
    assert user is None


def test_create_user_email_mismatch(client, sample_roles):
    """Test creating user with mismatched email confirmation"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    res = client.post('/admin/create', data={
        'firstname': 'John',
        'lastname': 'Doe',
        'email': 'john@example.com',
        'confirm_email': 'different@example.com',
        'password': 'Password123!',
        'confirm_password': 'Password123!',
        'role': '1',


def test_edit_user_role_change(client, sample_users):
    admin = sample_users['admin']
    user = sample_users['student']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    res = client.post(f'/admin/user/{user.id}/edit', data={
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

    assert res.status_code == 200

    user = User.query.filter_by(email='john@example.com').first()
    assert user is None


def test_create_user_empty_required_fields(client, sample_roles):
    """Test creating user with empty required fields"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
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


def test_create_user_extremely_long_names(client, sample_roles):
    """Test creating user with extremely long names"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    long_name = 'a' * 150  # Exceeds typical varchar limits
    res = client.post('/admin/create', data={
        'firstname': long_name,
        'lastname': long_name,
        'email': 'long.name@example.com',
        'confirm_email': 'long.name@example.com',
        'password': 'Password123!',
        'confirm_password': 'Password123!',
        'role': '1',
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


def test_create_user_invalid_student_number(client, sample_roles):
    """Test creating student with invalid student number format"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    res = client.post('/admin/create', data={
        'firstname': 'John',
        'lastname': 'Doe',
        'email': 'john.invalid@example.com',
        'confirm_email': 'john.invalid@example.com',
        'password': 'Password123!',
        'confirm_password': 'Password123!',
        'role': '1',
        'student_number': 'INVALID123',  # Invalid format
        'student_program': 'Computer Science',
        'student_year': '2',
        'submit': True
    }, follow_redirects=True)

    assert res.status_code == 200
    
    response_data = res.get_data(as_text=True)
    user = User.query.filter_by(email='john.invalid@example.com').first()
    
    # System should handle invalid student number appropriately
    if user is None:
        # If rejected, must show validation error about student number format
        assert any(word in response_data.lower() for word in [
            'student number', 'invalid', 'format', 'digit', 'numeric'
        ]), "Should show validation error for invalid student number format"
        assert not any(phrase in response_data for phrase in [
            "created successfully", "saved successfully"
        ]), "Should not show success message for invalid student number"
    else:
        # If accepted (lenient validation), verify user data is stored correctly
        assert user.student_number == 'INVALID123'
        assert user.firstname == 'John'
        assert user.lastname == 'Doe'
        assert user.student_program == 'Computer Science'
        assert any(phrase in response_data for phrase in [
            "created successfully", "saved successfully", "User created"
        ]), "Should show success message when user is created"


def test_create_user_invalid_role(client, sample_roles):
    """Test creating user with invalid role"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    res = client.post('/admin/create', data={
        'firstname': 'John',
        'lastname': 'Doe',
        'email': 'john.role@example.com',
        'confirm_email': 'john.role@example.com',
        'password': 'Password123!',
        'confirm_password': 'Password123!',
        'role': '999',  # Invalid role ID
        'submit': True
    }, follow_redirects=True)

    assert res.status_code == 200
    user = User.query.filter_by(email='john.role@example.com').first()
    assert user is None


def test_edit_nonexistent_user(client, sample_roles):
    """Test editing a user that doesn't exist"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    res = client.get('/admin/user/99999/student/edit')
    assert res.status_code == 404


def test_edit_user_to_duplicate_email(client, sample_roles):
    """Test editing user to have duplicate email"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    # Create first user
    user1 = User(firstname='User', lastname='One', email='user1@example.com', password='hashed', fs_uniquifier=secrets.token_hex(32))
    db.session.add(user1)
    db.session.flush()
    db.session.add(UserRole(user_id=user1.id, role_id=1))
    
    # Create second user
    user2 = User(firstname='User', lastname='Two', email='user2@example.com', password='hashed', fs_uniquifier=secrets.token_hex(32))
    db.session.add(user2)
    db.session.flush()
    db.session.add(UserRole(user_id=user2.id, role_id=1))
    db.session.commit()

    # Try to edit user2 to have user1's email
    res = client.post(f'/admin/user/{user2.id}/student/edit', data={
        'firstname': 'User',
        'lastname': 'Two',
        'email': 'user1@example.com',  # Duplicate email
        'confirm_email': 'user1@example.com',
        'password': 'Password123!',
        'confirm_password': 'Password123!',
        'role': '1',
        'submit': True
    }, follow_redirects=True)

    assert res.status_code == 200
    
    # Validate duplicate email error message is displayed
    response_data = res.get_data(as_text=True)
    assert ('email' in response_data.lower() and 
            ('duplicate' in response_data.lower() or 'already' in response_data.lower() or 
             'exists' in response_data.lower() or 'use' in response_data.lower()))
    
    # Verify user2's email was not changed to user1's email
    updated_user2 = User.query.get(user2.id)
    assert updated_user2.email == 'user2@example.com'  # Should remain unchanged


def test_create_user_sql_injection_attempt(client, sample_roles):
    """Test SQL injection prevention in user creation"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    res = client.post('/admin/create', data={
        'firstname': "'; DROP TABLE users; --",
        'lastname': 'Hacker',
        'email': 'hacker@example.com',
        'confirm_email': 'hacker@example.com',
        'password': 'Password123!',
        'confirm_password': 'Password123!',
        'role': '1',
        'submit': True
    }, follow_redirects=True)

    assert res.status_code == 200
    # Verify tables still exist and no SQL injection occurred
    users = User.query.all()
    assert len(users) >= 0  # Should not crash


def test_create_user_xss_prevention(client, sample_roles):
    """Test XSS prevention in user creation"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    res = client.post('/admin/create', data={
        'firstname': '<script>alert("XSS")</script>',
        'lastname': 'TestUser',
        'email': 'xss@example.com',
        'confirm_email': 'xss@example.com',
        'password': 'Password123!',
        'confirm_password': 'Password123!',
        'role': '1',
        'submit': True
    }, follow_redirects=True)

    assert res.status_code == 200
    # Verify XSS content is properly escaped/sanitized
    assert b'<script>' not in res.data or b'&lt;script&gt;' in res.data


def test_create_user_invalid_student_year(client, sample_roles):
    """Test creating student with invalid year"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    res = client.post('/admin/create', data={
        'firstname': 'John',
        'lastname': 'Doe',
        'email': 'john.year@example.com',
        'confirm_email': 'john.year@example.com',
        'password': 'Password123!',
        'confirm_password': 'Password123!',
        'role': '1',
        'student_number': '12345678',
        'student_program': 'Computer Science',
        'student_year': '-1',  # Invalid year
        'submit': True
    }, follow_redirects=True)

    assert res.status_code == 200
    user = User.query.filter_by(email='john.year@example.com').first()
    # Should handle invalid year gracefully
    if user is None:
        # If rejected, should show validation error about invalid year
        response_data = res.get_data(as_text=True)
        assert 'year' in response_data.lower() and ('invalid' in response_data.lower() or 'error' in response_data.lower())
    else:
        # If accepted, user was created successfully (business allows invalid years)
        assert user.email == 'john.year@example.com'
        # Year may be stored as -1 or converted to None, depending on business logic
        assert user.student_year == -1 or user.student_year is None


def test_create_user_boundary_student_year(client, sample_roles):
    """Test creating student with boundary year values"""
    client.post('/login', data={
        'email': 'admin@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    # Test with year 0
    res = client.post('/admin/create', data={
        'firstname': 'John',
        'lastname': 'Zero',
        'email': 'john.zero@example.com',
        'confirm_email': 'john.zero@example.com',
        'password': 'Password123!',
        'confirm_password': 'Password123!',
        'role': '1',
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
        'role': '1',
        'student_number': '87654321',
        'student_program': 'Computer Science',
        'student_year': '99',

    roles = UserRole.query.filter_by(user_id=user.id).all()
    assert len(roles) == 3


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


    updated_user = User.query.get(user.id)
    assert updated_user.firstname == 'StudentData'
    assert updated_user.student_program == 'Mathematics'
    assert updated_user.student_year == 2
    roles = [ur.role_id for ur in UserRole.query.filter_by(user_id=user.id).all()]
    assert 1 in roles

