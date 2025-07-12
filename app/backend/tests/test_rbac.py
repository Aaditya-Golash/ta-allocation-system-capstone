import pytest
from app import db
from app.models import UserRole

# ============ Student Role ============

def test_student_dashboard(client, sample_users):
    student = sample_users['student']
    client.post('/login', data={
        'email': student.email,
        'password': 'dummyhash1'
    }, follow_redirects=True)

    response = client.get('/students/dashboard')
    assert response.status_code == 200
    with client.session_transaction() as sess:
        assert sess.get('current_role') == 'student'
    assert b'Available TA Positions' in response.data


def test_student_access_instructor_dashboard(client, sample_users):
    student = sample_users['student']
    client.post('/login', data={
        'email': student.email,
        'password': 'dummyhash1'
    }, follow_redirects=True)

    response = client.get('/instructors/')
    assert response.status_code == 403  # Forbidden


def test_student_access_coordinator_dashboard(client, sample_users):
    student = sample_users['student']
    client.post('/login', data={
        'email': student.email,
        'password': 'dummyhash1'
    }, follow_redirects=True)

    response = client.get('/coordinator/')
    assert response.status_code == 403  # Forbidden


def test_student_access_admin_dashboard(client, sample_users):
    student = sample_users['student']
    client.post('/login', data={
        'email': student.email,
        'password': 'dummyhash1'
    }, follow_redirects=True)

    response = client.get('/admin/')
    assert response.status_code == 403  # Forbidden


def test_student_with_instructor_role(client , sample_users):
    student_id = sample_users['student'].id
    student = sample_users['student']
    # Assign instructor role to student
    add_instructor = UserRole(user_id=student_id, role_id=2)
    db.session.add(add_instructor)
    db.session.commit()

    client.post('/login', data={
        'email': student.email,
        'password': 'dummyhash1'
    }, follow_redirects=True)

    # Check if student can access instructor dashboard
    response = client.get('/instructors/')
    assert response.status_code == 200 # first page is instructor dashboard
    with client.session_transaction() as sess:
        assert sess.get('current_role') == 'instructor'
    assert b'Instructor Dashboard' in response.data


# ============ Instructor Role ============

def test_instructor_dashboard(client, sample_users):
    instructor = sample_users['instructor']
    
    client.post('/login', data={
        'email': instructor.email,
        'password': 'dummyhash2'
    }, follow_redirects=True)

    response = client.get('/instructors/')
    assert response.status_code == 200
    with client.session_transaction() as sess:
        assert sess.get('current_role') == 'instructor'
    assert b'Instructor Dashboard' in response.data


def test_instructor_access_student_dashboard(client, sample_users):
    instructor = sample_users['instructor']
    client.post('/login', data={
        'email': instructor.email,
        'password': 'dummyhash2'
    }, follow_redirects=True)

    response = client.get('/students/dashboard')
    assert response.status_code == 403  # Forbidden


def test_instructor_access_coordinator_dashboard(client, sample_users):
    instructor = sample_users['instructor']
    client.post('/login', data={
        'email': instructor.email,
        'password': 'dummyhash2'
    }, follow_redirects=True)

    response = client.get('/coordinator/')
    assert response.status_code == 403  # Forbidden


def test_instructor_access_admin_dashboard(client, sample_users):
    instructor = sample_users['instructor']
    client.post('/login', data={
        'email': instructor.email,
        'password': 'dummyhash2'
    }, follow_redirects=True)

    response = client.get('/admin/')
    assert response.status_code == 403  # Forbidden


def test_instructor_with_coordinator_role(client, sample_users):
    instructor_id = sample_users['instructor'].id
    instructor = sample_users['instructor']
    # Assign coordinator role to instructor
    add_coordinator = UserRole(user_id=instructor_id, role_id=3)
    db.session.add(add_coordinator)
    db.session.commit()

    client.post('/login', data={
        'email': instructor.email,
        'password': 'dummyhash2'
    }, follow_redirects=True)

    response = client.get('/coordinator/')
    assert response.status_code == 200  # first page is coordinator dashboard
    with client.session_transaction() as sess:
        assert sess.get('current_role') == 'scheduler' 


# ============ Coordinator Role ============

def test_coordinator_dashboard(client, sample_users):
    coordinator = sample_users['coordinator']
    client.post('/login', data={
        'email': coordinator.email,
        'password': 'dummyhash3'
    }, follow_redirects=True)

    response = client.get('/coordinator/')
    assert response.status_code == 200
    with client.session_transaction() as sess:
        assert sess.get('current_role') == 'scheduler'
    assert b'Coordinator Dashboard' in response.data


def test_coordinator_access_student_dashboard(client, sample_users):
    coordinator = sample_users['coordinator']
    client.post('/login', data={
        'email': coordinator.email,
        'password': 'dummyhash3'
    }, follow_redirects=True)

    response = client.get('/students/dashboard')
    assert response.status_code == 403  # Forbidden


def test_coordinator_access_instructor_dashboard(client, sample_users):
    coordinator = sample_users['coordinator']
    client.post('/login', data={
        'email': coordinator.email,
        'password': 'dummyhash3'
    }, follow_redirects=True)

    response = client.get('/instructors/')
    assert response.status_code == 403  # Forbidden


def test_coordinator_access_admin_dashboard(client, sample_users):
    coordinator = sample_users['coordinator']
    client.post('/login', data={
        'email': coordinator.email,
        'password': 'dummyhash3'
    }, follow_redirects=True)

    response = client.get('/admin/')
    assert response.status_code == 403  # Forbidden


def test_coordinator_with_admin_role(client, sample_users):
    coordinator_id = sample_users['coordinator'].id
    coordinator = sample_users['coordinator']
    # Assign admin role to coordinator
    add_admin = UserRole(user_id=coordinator_id, role_id=4)
    db.session.add(add_admin)
    db.session.commit()

    client.post('/login', data={
        'email': coordinator.email,
        'password': 'dummyhash3'
    }, follow_redirects=True)

    response = client.get('/admin/')
    assert response.status_code == 200  # first page is admin dashboard
    

# ============ Admin Role ============

def test_admin_dashboard(client, sample_users):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    response = client.get('/admin/')
    assert response.status_code == 200
    with client.session_transaction() as sess:
        assert sess.get('current_role') == 'admin'
    assert b'Recent Activities' in response.data
    assert b'Date Setting' in response.data


def test_admin_access_student_dashboard(client, sample_users):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    response = client.get('/students/dashboard')
    assert response.status_code == 403  # Forbidden


def test_admin_access_instructor_dashboard(client, sample_users):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    response = client.get('/instructors/')
    assert response.status_code == 403  # Forbidden


def test_admin_access_coordinator_dashboard(client, sample_users):
    admin = sample_users['admin']
    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    response = client.get('/coordinator/')
    assert response.status_code == 403  # Forbidden


def test_admin_with_coordinator_role(client, sample_users):
    admin_id = sample_users['admin'].id
    admin = sample_users['admin']
    # Assign coordinator role to admin
    add_coordinator = UserRole(user_id=admin_id, role_id=3)
    db.session.add(add_coordinator)
    db.session.commit()

    client.post('/login', data={
        'email': admin.email,
        'password': 'dummyhash4'
    }, follow_redirects=True)

    response = client.get('/admin/')
    assert response.status_code == 200  # first page is admin dashboard
    with client.session_transaction() as sess:
        assert sess.get('current_role') == 'admin' # should still be admin
    assert b'Recent Activities' in response.data
    assert b'Date Setting' in response.data
