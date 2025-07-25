import pytest
from datetime import datetime, time
from flask import url_for
from app.models import StudentAvailability, DayOfWeek, TAAssignment, Course, User, Role, UserRole
from app.extensions import db

def create_time(hour, minute=0):
    """Helper function to create time objects compatible with SQLite"""
    return datetime.strptime(f"{hour:02d}:{minute:02d}", "%H:%M").time()

@pytest.fixture
def student_user(client, db_session):
    """Create a test student user"""
    from flask_security import hash_password
    user = User(
        email='student@test.com',
        password=hash_password('password123'),
        firstname='Test',
        lastname='Student',
        fs_uniquifier='test123',
        active=True
    )
    db_session.add(user)
    db_session.commit()
    
    # Add student role
    student_role = Role.query.filter_by(name='student').first()
    if not student_role:
        student_role = Role(name='student')
        db.session.add(student_role)
        db_session.commit()
    
    user_role = UserRole(user_id=user.id, role_id=student_role.id)
    db_session.add(user_role)
    db_session.commit()
    return user

@pytest.fixture
def gta_user(client, db_session):
    """Create a test GTA user"""
    from flask_security import hash_password
    user = User(
        email='gta@test.com',
        password=hash_password('password123'),
        firstname='Test',
        lastname='GTA',
        fs_uniquifier='test456',
        active=True
    )
    db_session.add(user)
    db_session.commit()
    
    # Add GTA role
    gta_role = Role.query.filter_by(name='GTA').first()
    if not gta_role:
        gta_role = Role(name='GTA')
        db.session.add(gta_role)
        db_session.commit()
    
    user_role = UserRole(user_id=user.id, role_id=gta_role.id)
    db_session.add(user_role)
    
    # Also add student role as GTAs are also students
    student_role = Role.query.filter_by(name='student').first()
    if not student_role:
        student_role = Role(name='student')
        db.session.add(student_role)
        db_session.commit()
    
    user_role = UserRole(user_id=user.id, role_id=student_role.id)
    db_session.add(user_role)
    db_session.commit()
    return user

@pytest.fixture
def test_course(db_session):
    """Create a test course"""
    course = Course(
        course_code='COSC101',
        title='Test Course',
        section='001',
        term='Winter 2024'
    )
    db_session.add(course)
    db_session.commit()
    return course

class TestCalendarView:
    """Test calendar view functionality"""

    def test_calendar_access_permissions(self, client):
        """Test calendar access permissions"""
        # Unauthenticated user should be redirected to login
        response = client.get(url_for('students.availability'))
        assert response.status_code == 403  # Flask-Security uses 403 for unauthorized

    def test_student_calendar_view(self, client, student_user):
        """Test basic calendar view for students"""
        # Login
        response = client.post('/login', data={
            'email': student_user.email,
            'password': 'password123'
        }, follow_redirects=True)
        assert response.status_code == 200

        # Check calendar view
        response = client.get(url_for('students.availability'))
        assert response.status_code == 200
        assert b'availability-calendar' in response.data
        assert b'calendar-header' in response.data
        assert b'calendar-body' in response.data
        assert b'calendar-legend' in response.data

    def test_availability_management(self, client, student_user):
        """Test adding and updating availability"""
        # Login
        client.post('/login', data={
            'email': student_user.email,
            'password': 'password123'
        }, follow_redirects=True)

        # Add availability
        response = client.post(url_for('students.availability'), data={
            'availability': ['Monday_09:00', 'Wednesday_14:00']
        }, follow_redirects=True)
        assert response.status_code == 200

        # Verify slots
        slots = StudentAvailability.query.filter_by(user_id=student_user.id).all()
        assert len(slots) == 2
        assert any(s.day_of_week == DayOfWeek.Monday and s.start_time == create_time(9) for s in slots)
        assert any(s.day_of_week == DayOfWeek.Wednesday and s.start_time == create_time(14) for s in slots)

        # Update availability
        response = client.post(url_for('students.availability'), data={
            'availability': ['Tuesday_10:00']
        }, follow_redirects=True)
        assert response.status_code == 200

        # Verify updated slots
        slots = StudentAvailability.query.filter_by(user_id=student_user.id).all()
        assert len(slots) == 1
        assert slots[0].day_of_week == DayOfWeek.Tuesday
        assert slots[0].start_time == create_time(10)

    def test_gta_exam_schedule(self, client, gta_user, test_course, db_session):
        """Test GTA exam schedule display"""
        # Login
        client.post('/login', data={
            'email': gta_user.email,
            'password': 'password123'
        }, follow_redirects=True)

        # Create regular and exam assignments
        assignments = [
            TAAssignment(
                student_id=gta_user.id,
                course_id=test_course.id,
                staff_email=gta_user.email,
                assignment_start_date=datetime.now().date(),
                assignment_end_date=datetime.now().date(),
                lab_section='L01'
            ),
            TAAssignment(
                student_id=gta_user.id,
                course_id=test_course.id,
                staff_email=gta_user.email,
                assignment_start_date=datetime.now().date(),
                assignment_end_date=datetime.now().date(),
                lab_section='FINAL',
                is_final_exam=True
            )
        ]
        for assignment in assignments:
            db_session.add(assignment)
        db_session.commit()

        # Check calendar view
        response = client.get(url_for('students.availability'))
        assert response.status_code == 200
        assert b'availability-calendar' in response.data
        assert b'calendar-legend' in response.data
        assert b'final-exam' in response.data 