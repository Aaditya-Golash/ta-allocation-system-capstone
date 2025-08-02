import pytest
from datetime import datetime, time
from flask import url_for
from app.models import (
    StudentAvailability, DayOfWeek, TAAssignment, Course, User,
    Role, UserRole, CourseSchedule
)
from app.extensions import db

def create_time(hour, minute=0):
    """Helper function to create time objects compatible with SQLite"""
    return datetime.strptime(f"{hour:02d}:{minute:02d}", "%H:%M").time()

@pytest.fixture
def setup_roles(db_session):
    """Create necessary roles"""
    roles = {}
    for role_name in ['student']:
        role = Role.query.filter_by(name=role_name).first()
        if not role:
            role = Role(name=role_name)
            db.session.add(role)
        roles[role_name] = role
    db_session.commit()
    return roles

@pytest.fixture
def setup_users(db_session, setup_roles):
    """Create test users with different roles"""
    from flask_security import hash_password
    users = {}
    
    # Create student
    student = User(
        email='student@test.com',
        password=hash_password('password123'),
        firstname='Test',
        lastname='Student',
        fs_uniquifier='test123',
        active=True
    )
    db_session.add(student)
    db_session.commit()
    db_session.add(UserRole(user_id=student.id, role_id=setup_roles['student'].id))
    users['student'] = student

    # Create graduate student
    graduate = User(
        email='graduate@test.com',
        password=hash_password('password123'),
        firstname='Test',
        lastname='Graduate',
        fs_uniquifier='test456',
        active=True
    )
    db_session.add(graduate)
    db_session.commit()
    db_session.add(UserRole(user_id=graduate.id, role_id=setup_roles['student'].id))
    
    # Create student profile with graduate degree
    from app.models import StudentProfile
    profile = StudentProfile(
        user_id=graduate.id,
        application_info={'degree': 'Master'}
    )
    db_session.add(profile)
    users['graduate'] = graduate

    db_session.commit()
    return users

@pytest.fixture
def setup_course(db_session):
    """Create a test course with schedule"""
    course = Course(
        course_code='COSC101',
        title='Test Course',
        section='001',
        term='Winter 2024'
    )
    db_session.add(course)
    db_session.commit()

    # Add course schedule
    schedule = CourseSchedule(
        course_id=course.id,
        day_of_week=DayOfWeek.Monday,
        start_time=create_time(10),
        end_time=create_time(11)
    )
    db_session.add(schedule)
    db_session.commit()
    return course

class TestCalendarIntegration:
    """Integration tests for calendar functionality"""

    def test_student_availability_workflow(self, client, setup_users):
        """Test complete student availability workflow"""
        # 1. Login as student
        response = client.post('/login', data={
            'email': setup_users['student'].email,
            'password': 'password123'
        }, follow_redirects=True)
        assert response.status_code == 200

        # 2. Initial calendar view
        response = client.get(url_for('students.availability'))
        assert response.status_code == 200
        assert b'availability-calendar' in response.data
        assert b'calendar-header' in response.data
        assert b'calendar-body' in response.data
        assert b'calendar-legend' in response.data

        # 3. Set initial availability
        response = client.post(url_for('students.availability'), data={
            'availability': ['Monday_09:00', 'Wednesday_14:00']
        }, follow_redirects=True)
        assert response.status_code == 200

        # 4. Verify initial slots
        slots = StudentAvailability.query.filter_by(user_id=setup_users['student'].id).all()
        assert len(slots) == 2
        assert any(s.day_of_week == DayOfWeek.Monday and s.start_time == create_time(9) for s in slots)
        assert any(s.day_of_week == DayOfWeek.Wednesday and s.start_time == create_time(14) for s in slots)

        # 5. Update availability
        response = client.post(url_for('students.availability'), data={
            'availability': ['Tuesday_10:00']
        }, follow_redirects=True)
        assert response.status_code == 200

        # 6. Verify updated slots
        slots = StudentAvailability.query.filter_by(user_id=setup_users['student'].id).all()
        assert len(slots) == 1
        assert slots[0].day_of_week == DayOfWeek.Tuesday
        assert slots[0].start_time == create_time(10)

    def test_graduate_calendar_workflow(self, client, setup_users, setup_course, db_session):
        """Test complete graduate student calendar workflow with exam assignments"""
        # 1. Login as graduate student
        response = client.post('/login', data={
            'email': setup_users['graduate'].email,
            'password': 'password123'
        }, follow_redirects=True)
        assert response.status_code == 200

        # 2. Initial calendar view
        response = client.get(url_for('students.availability'))
        assert response.status_code == 200
        assert b'availability-calendar' in response.data
        assert b'calendar-legend' in response.data

        # 3. Create assignments
        assignments = [
            TAAssignment(  # Regular lab assignment
                student_id=setup_users['graduate'].id,
                course_id=setup_course.id,
                staff_email=setup_users['graduate'].email,
                assignment_start_date=datetime.now().date(),
                assignment_end_date=datetime.now().date(),
                lab_section='L01'
            ),
            TAAssignment(  # Final exam assignment
                student_id=setup_users['graduate'].id,
                course_id=setup_course.id,
                staff_email=setup_users['graduate'].email,
                assignment_start_date=datetime.now().date(),
                assignment_end_date=datetime.now().date(),
                lab_section='FINAL',
                is_final_exam=True
            )
        ]
        for assignment in assignments:
            db_session.add(assignment)
        db_session.commit()

        # 4. Check calendar with assignments
        response = client.get(url_for('students.availability'))
        assert response.status_code == 200
        assert b'availability-calendar' in response.data
        assert b'calendar-legend' in response.data
        assert b'final-exam' in response.data

        # 5. Set availability around assignments
        response = client.post(url_for('students.availability'), data={
            'availability': ['Monday_11:00', 'Tuesday_14:00']
        }, follow_redirects=True)
        assert response.status_code == 200

        # 6. Verify final state
        slots = StudentAvailability.query.filter_by(user_id=setup_users['graduate'].id).all()
        assert len(slots) == 2
        assert any(s.day_of_week == DayOfWeek.Monday and s.start_time == create_time(11) for s in slots)
        assert any(s.day_of_week == DayOfWeek.Tuesday and s.start_time == create_time(14) for s in slots) 