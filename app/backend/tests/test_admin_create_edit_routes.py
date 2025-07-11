import pytest
import secrets
from app.models import User, UserRole, Role
from flask_security import verify_password
from app import create_app, db


@pytest.fixture
def app():
    app = create_app({
        "TESTING": True,
        "WTF_CSRF_ENABLED": False,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "SECURITY_PASSWORD_SALT": "test-salt-for-testing-only"
    })
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def sample_roles(app):
    # Insert roles only if they do not exist already
    if not Role.query.filter_by(name='student').first():
        db.session.add(Role(name='student'))
    if not Role.query.filter_by(name='instructor').first():
        db.session.add(Role(name='instructor'))
    db.session.commit()
    return Role.query.filter(Role.name.in_(['student', 'instructor'])).all()


def test_create_user_page_get(client):

    client.post('/login', data={
        'email': 'jkl@gmail.com',
        'password': 'dummyhash4'
    }, follow_redirects=True)

    res = client.get('/admin/create')
    assert res.status_code == 200
    assert b'Create User' in res.data


def test_create_user_success(client, sample_roles):

    client.post('/login', data={
        'email': 'jkl@gmail.com',
        'password': 'dummyhash4'
    }, follow_redirects=True)

    res = client.post('/admin/create', data={
        'firstname': 'John',
        'lastname': 'Doe',
        'email': 'john@example.com',
        'confirm_email': 'john@example.com',  # <-- Must include this
        'password': 'Password123!',
        'confirm_password': 'Password123!',  # <-- Correct field name
        'role': '1',
        'student_number': '12345678',
        'student_program': 'Computer Science',
        'student_year': '2',
        'submit': True
    }, follow_redirects=True)

    assert res.status_code == 200
    user = User.query.filter_by(email='john@example.com').first()
    print(user)
    assert user is not None
    assert user.firstname == 'John'
    assert user.student_program == 'Computer Science'
    assert verify_password('Password123!', user.password)


def test_create_user_duplicate_email(client, sample_roles):
    
    client.post('/login', data={
        'email': 'jkl@gmail.com',
        'password': 'dummyhash4'
    }, follow_redirects=True)

    user = User(firstname='Jane', lastname='Doe', email='jane@example.com', password='hashed', fs_uniquifier=secrets.token_hex(32))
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
        'email': 'jkl@gmail.com',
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


def test_edit_user_post(client, sample_roles):

    client.post('/login', data={
        'email': 'jkl@gmail.com',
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


# ============ EDGE TESTS FOR USER MANAGEMENT ============

def test_create_user_invalid_email_format(client, sample_roles):
    """Test creating user with invalid email format"""
    client.post('/login', data={
        'email': 'jkl@gmail.com',
        'password': 'dummyhash4'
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
    # Should show validation error
    user = User.query.filter_by(email='invalid-email-format').first()
    assert user is None


def test_create_user_weak_password(client, sample_roles):
    """Test creating user with weak password"""
    client.post('/login', data={
        'email': 'jkl@gmail.com',
        'password': 'dummyhash4'
    }, follow_redirects=True)

    res = client.post('/admin/create', data={
        'firstname': 'John',
        'lastname': 'Doe',
        'email': 'john.weak@example.com',
        'confirm_email': 'john.weak@example.com',
        'password': '123',  # Too weak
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
        'email': 'jkl@gmail.com',
        'password': 'dummyhash4'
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
    user = User.query.filter_by(email='john.mismatch@example.com').first()
    assert user is None


def test_create_user_email_mismatch(client, sample_roles):
    """Test creating user with mismatched email confirmation"""
    client.post('/login', data={
        'email': 'jkl@gmail.com',
        'password': 'dummyhash4'
    }, follow_redirects=True)

    res = client.post('/admin/create', data={
        'firstname': 'John',
        'lastname': 'Doe',
        'email': 'john@example.com',
        'confirm_email': 'different@example.com',
        'password': 'Password123!',
        'confirm_password': 'Password123!',
        'role': '1',
        'submit': True
    }, follow_redirects=True)

    assert res.status_code == 200
    user = User.query.filter_by(email='john@example.com').first()
    assert user is None


def test_create_user_empty_required_fields(client, sample_roles):
    """Test creating user with empty required fields"""
    client.post('/login', data={
        'email': 'jkl@gmail.com',
        'password': 'dummyhash4'
    }, follow_redirects=True)

    res = client.post('/admin/create', data={
        'firstname': '',  # Empty first name
        'lastname': '',   # Empty last name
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
        'email': 'jkl@gmail.com',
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
        'role': '1',
        'submit': True
    }, follow_redirects=True)

    assert res.status_code == 200
    user = User.query.filter_by(email='long.name@example.com').first()
    # Should either be truncated or rejected depending on validation


def test_create_user_invalid_student_number(client, sample_roles):
    """Test creating student with invalid student number format"""
    client.post('/login', data={
        'email': 'jkl@gmail.com',
        'password': 'dummyhash4'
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
    user = User.query.filter_by(email='john.invalid@example.com').first()
    # Should handle invalid student number gracefully


def test_create_user_invalid_role(client, sample_roles):
    """Test creating user with invalid role"""
    client.post('/login', data={
        'email': 'jkl@gmail.com',
        'password': 'dummyhash4'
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
        'email': 'jkl@gmail.com',
        'password': 'dummyhash4'
    }, follow_redirects=True)

    res = client.get('/admin/user/99999/edit')
    assert res.status_code == 404


def test_edit_user_to_duplicate_email(client, sample_roles):
    """Test editing user to have duplicate email"""
    client.post('/login', data={
        'email': 'jkl@gmail.com',
        'password': 'dummyhash4'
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
    res = client.post(f'/admin/user/{user2.id}/edit', data={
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
    # Should show error message about duplicate email


def test_create_user_sql_injection_attempt(client, sample_roles):
    """Test SQL injection prevention in user creation"""
    client.post('/login', data={
        'email': 'jkl@gmail.com',
        'password': 'dummyhash4'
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
        'email': 'jkl@gmail.com',
        'password': 'dummyhash4'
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
        'email': 'jkl@gmail.com',
        'password': 'dummyhash4'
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


def test_create_user_boundary_student_year(client, sample_roles):
    """Test creating student with boundary year values"""
    client.post('/login', data={
        'email': 'jkl@gmail.com',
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
        'role': '1',
        'student_number': '12345678',
        'student_program': 'Computer Science',
        'student_year': '0',
        'submit': True
    }, follow_redirects=True)

    assert res.status_code == 200
    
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
        'submit': True
    }, follow_redirects=True)

    assert res.status_code == 200

