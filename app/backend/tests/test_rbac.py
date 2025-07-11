import pytest
from app import create_app, db
from app.models import User, UserRole
import secrets


@pytest.fixture
def app():
    app = create_app({
        "TESTING": True,
        "WTF_CSRF_ENABLED": False,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
    })
    with app.app_context():
        db.create_all()

        # Create User
        student = User(firstname="Jane", lastname="Doe", email="aaa@gmail.com", password="dummyhash1", fs_uniquifier=secrets.token_hex(16))
        # Create Instructor
        instructor = User(firstname="Alex", lastname="Smith", email="zzz@gmail.com", password="dummyhash2", fs_uniquifier=secrets.token_hex(16))
        # Create Coordinator
        coordinator = User(firstname="Sam", lastname="Brown", email="bbb@gmail.com", password="dummyhash3", fs_uniquifier=secrets.token_hex(16))
        #Create Admin
        admin = User(firstname="Admin", lastname="User", email="ccc@gmail.com", password="dummyhash4", fs_uniquifier=secrets.token_hex(16))
        db.session.add_all([student, instructor, coordinator, admin])
        db.session.flush()

        # Assign Roles
        student_role = UserRole(user_id=student.id, role_id=1)
        instructor_role = UserRole(user_id=instructor.id, role_id=2)
        coordinator_role = UserRole(user_id=coordinator.id, role_id=3)
        admin_role = UserRole(user_id=admin.id, role_id=4)
        db.session.add_all([student_role, instructor_role, coordinator_role, admin_role])

        db.session.commit()

        yield app, student.id, instructor.id, coordinator.id, admin.id
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    app, _, _, _, _= app
    return app.test_client()


# ============ Student Role ============

def test_student_dashboard(client):
    
    client.post('/login', data={
        'email': 'aaa@gmail.com',
        'password': 'dummyhash1'
    }, follow_redirects=True)

    response = client.get('/students/dashboard')
    assert response.status_code == 200
    with client.session_transaction() as sess:
        assert sess.get('current_role') == 'student'
    assert b'Available TA Positions' in response.data


def test_student_access_instructor_dashboard(client):
    client.post('/login', data={
        'email': 'aaa@gmail.com',
        'password': 'dummyhash1'
    }, follow_redirects=True)

    response = client.get('/instructors/')
    assert response.status_code == 403  # Forbidden


def test_student_access_coordinator_dashboard(client):
    client.post('/login', data={
        'email': 'aaa@gmail.com',
        'password': 'dummyhash1'
    }, follow_redirects=True)

    response = client.get('/coordinator/')
    assert response.status_code == 403  # Forbidden


def test_student_access_admin_dashboard(client):
    client.post('/login', data={
        'email': 'aaa@gmail.com',
        'password': 'dummyhash1'
    }, follow_redirects=True)

    response = client.get('/admin/')
    assert response.status_code == 403  # Forbidden


def test_student_with_instructor_role(app, client):
    app, student_id, _, _, _ = app

    # Assign instructor role to student
    add_instructor = UserRole(user_id=student_id, role_id=2)
    db.session.add(add_instructor)
    db.session.commit()

    client.post('/login', data={
        'email': 'aaa@gmail.com',
        'password': 'dummyhash1'
    }, follow_redirects=True)

    # Check if student can access instructor dashboard
    response = client.get('/instructors/')
    assert response.status_code == 200 # first page is instructor dashboard
    with client.session_transaction() as sess:
        assert sess.get('current_role') == 'instructor'
    assert b'Instructor Dashboard' in response.data


# ============ Instructor Role ============

def test_instructor_dashboard(client):
    
    client.post('/login', data={
        'email': 'zzz@gmail.com',
        'password': 'dummyhash2'
    }, follow_redirects=True)

    response = client.get('/instructors/')
    assert response.status_code == 200
    with client.session_transaction() as sess:
        assert sess.get('current_role') == 'instructor'
    assert b'Instructor Dashboard' in response.data


def test_instructor_access_student_dashboard(client):

    client.post('/login', data={
        'email': 'zzz@gmail.com',
        'password': 'dummyhash2'
    }, follow_redirects=True)

    response = client.get('/students/dashboard')
    assert response.status_code == 403  # Forbidden


def test_instructor_access_coordinator_dashboard(client):

    client.post('/login', data={
        'email': 'zzz@gmail.com',
        'password': 'dummyhash2'
    }, follow_redirects=True)

    response = client.get('/coordinator/')
    assert response.status_code == 403  # Forbidden


def test_instructor_access_admin_dashboard(client):

    client.post('/login', data={
        'email': 'zzz@gmail.com',
        'password': 'dummyhash2'
    }, follow_redirects=True)

    response = client.get('/admin/')
    assert response.status_code == 403  # Forbidden


def test_instructor_with_coordinator_role(app, client):
    app, _, instructor_id, _, _ = app

    # Assign coordinator role to instructor
    add_coordinator = UserRole(user_id=instructor_id, role_id=3)
    db.session.add(add_coordinator)
    db.session.commit()

    client.post('/login', data={
        'email': 'zzz@gmail.com',
        'password': 'dummyhash2'
    }, follow_redirects=True)

    response = client.get('/coordinator/')
    assert response.status_code == 200  # first page is coordinator dashboard
    with client.session_transaction() as sess:
        assert sess.get('current_role') == 'scheduler' 


# ============ Coordinator Role ============

def test_coordinator_dashboard(client):
    
    client.post('/login', data={
        'email': 'bbb@gmail.com',
        'password': 'dummyhash3'
    }, follow_redirects=True)

    response = client.get('/coordinator/')
    assert response.status_code == 200
    with client.session_transaction() as sess:
        assert sess.get('current_role') == 'scheduler'
    assert b'Coordinator Dashboard' in response.data


def test_coordinator_access_student_dashboard(client):

    client.post('/login', data={
        'email': 'bbb@gmail.com',
        'password': 'dummyhash3'
    }, follow_redirects=True)

    response = client.get('/students/dashboard')
    assert response.status_code == 403  # Forbidden


def test_coordinator_access_instructor_dashboard(client):

    client.post('/login', data={
        'email': 'bbb@gmail.com',
        'password': 'dummyhash3'
    }, follow_redirects=True)

    response = client.get('/instructors/')
    assert response.status_code == 403  # Forbidden


def test_coordinator_access_admin_dashboard(client):

    client.post('/login', data={
        'email': 'bbb@gmail.com',
        'password': 'dummyhash3'
    }, follow_redirects=True)

    response = client.get('/admin/')
    assert response.status_code == 403  # Forbidden


def test_coordinator_with_admin_role(app, client):
    app, _, _, coordinator_id, _ = app

    # Assign admin role to coordinator
    add_admin = UserRole(user_id=coordinator_id, role_id=4)
    db.session.add(add_admin)
    db.session.commit()

    client.post('/login', data={
        'email': 'bbb@gmail.com',
        'password': 'dummyhash3'
    }, follow_redirects=True)

    response = client.get('/admin/')
    assert response.status_code == 200  # first page is admin dashboard
    

# ============ Admin Role ============

def test_admin_dashboard(client):
    
    client.post('/login', data={
        'email': 'ccc@gmail.com',
        'password': 'dummyhash4'
    }, follow_redirects=True)

    response = client.get('/admin/')
    assert response.status_code == 200
    with client.session_transaction() as sess:
        assert sess.get('current_role') == 'admin'
    assert b'Recent Activities' in response.data
    assert b'Date Setting' in response.data


def test_admin_access_student_dashboard(client):

    client.post('/login', data={
        'email': 'ccc@gmail.com',
        'password': 'dummyhash4'
    }, follow_redirects=True)

    response = client.get('/students/dashboard')
    assert response.status_code == 403  # Forbidden


def test_admin_access_instructor_dashboard(client):

    client.post('/login', data={
        'email': 'ccc@gmail.com',
        'password': 'dummyhash4'
    }, follow_redirects=True)

    response = client.get('/instructors/')
    assert response.status_code == 403  # Forbidden


def test_admin_access_coordinator_dashboard(client):

    client.post('/login', data={
        'email': 'ccc@gmail.com',
        'password': 'dummyhash4'
    }, follow_redirects=True)

    response = client.get('/coordinator/')
    assert response.status_code == 403  # Forbidden


def test_admin_with_coordinator_role(app, client):
    app, _, _, _, admin_id = app

    # Assign coordinator role to admin
    add_coordinator = UserRole(user_id=admin_id, role_id=3)
    db.session.add(add_coordinator)
    db.session.commit()

    client.post('/login', data={
        'email': 'ccc@gmail.com',
        'password': 'dummyhash4'
    }, follow_redirects=True)

    response = client.get('/admin/')
    assert response.status_code == 200  # first page is admin dashboard
    with client.session_transaction() as sess:
        assert sess.get('current_role') == 'admin' # should still be admin
    assert b'Recent Activities' in response.data
    assert b'Date Setting' in response.data
