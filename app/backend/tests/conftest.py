import pytest
from datetime import time, date, datetime, timezone
import io
from flask import url_for
import secrets
from app import create_app, db
from app.models import (
    Course, DayOfWeek, LabSchedule, TAApplication, TAAssignment,
    TAReview, TARequest, User, Role, UserRole, InstructorRequestResponse,
    StudentProfile, Term
)
from flask_security import hash_password

@pytest.fixture
def app():
    """Create and configure a new app instance for each test."""
    config = {
        "TESTING": True,
        "WTF_CSRF_ENABLED": False,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "SERVER_NAME": "localhost",
        "APPLICATION_ROOT": "/",
        "PREFERRED_URL_SCHEME": "http",
        "SECURITY_PASSWORD_SALT": "test-salt-for-testing-only",
        "SECURITY_RECOVERABLE": True,
        "SECURITY_SEND_REGISTER_EMAIL": True,
        "SECURITY_CONFIRMABLE": False
    }

    app = create_app(config)
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    """A test client for the app."""
    return app.test_client()

@pytest.fixture
def sample_roles(app):
    """Ensure roles exist and return them as a dict keyed by name."""
    roles = {}
    for role_name in ["student", "instructor", "scheduler", "admin"]:
        role = Role.query.filter_by(name=role_name).first()
        if not role:
            role = Role(name=role_name)
            db.session.add(role)
        roles[role_name] = role
    db.session.commit()
    return roles

@pytest.fixture
def db_session(app):
    """Shortcut to the DB session."""
    yield db.session

@pytest.fixture
def sample_users(app, sample_roles):
    """Create and return sample users with roles."""
    student = User(
        firstname="Jane", lastname="Doe", email="aaa@gmail.com",
        password=hash_password("dummyhash1"),
        fs_uniquifier=secrets.token_hex(16),
        student_number="12345678", student_program="Computer Science",
        student_year=4
    )
    instructor = User(
        firstname="Alex", lastname="Smith", email="zzz@gmail.com",
        password=hash_password("dummyhash2"),
        fs_uniquifier=secrets.token_hex(16)
    )
    coordinator = User(
        firstname="Sam", lastname="Brown", email="bbb@gmail.com",
        password=hash_password("dummyhash3"),
        fs_uniquifier=secrets.token_hex(16)
    )
    admin = User(
        firstname="Admin", lastname="User", email="ccc@gmail.com",
        password=hash_password("dummyhash4"),
        fs_uniquifier=secrets.token_hex(16)
    )

    db.session.add_all([student, instructor, coordinator, admin])
    db.session.flush()

    db.session.add_all([
        UserRole(user_id=student.id, role_id=sample_roles["student"].id),
        UserRole(user_id=instructor.id, role_id=sample_roles["instructor"].id),
        UserRole(user_id=coordinator.id, role_id=sample_roles["scheduler"].id),
        UserRole(user_id=admin.id, role_id=sample_roles["admin"].id),
    ])
    db.session.commit()

    return {
        "student": student,
        "instructor": instructor,
        "coordinator": coordinator,
        "admin": admin,
    }

@pytest.fixture
def new_user(app, client):
    """Register a new student user."""
    data = {
        'firstname': 'John',
        'lastname': 'Doe',
        'email': 'john.doe@gmail.com',
        'password': 'Password123!',
        'password_confirm': 'Password123!',
        'student_number': '24680864',
        'student_program': 'Computer Science',
        'student_year': '4',
    }
    files = {
        'student_profile_picture': (io.BytesIO(b"image content"), 'pic.jpg')
    }

    with app.test_request_context():
        client.post(
            url_for('auth.user_register'),
            data={**data, **files},
            content_type='multipart/form-data',
            follow_redirects=False
        )
    return User.query.filter_by(email=data['email']).first()

@pytest.fixture
def sample_course(app, sample_users):
    """Create sample courses."""
    instructor = sample_users['instructor']
    course = Course(
        course_code="COSC499", title="Capstone Project", section="001",
        term='2025W2', instructor_id=instructor.id,
        coordinator_id=sample_users['coordinator'].id,
        is_active=True
    )
    course_2 = Course(
        course_code="COSC328", title="Computer Network", section="001",
        term='2025W2', instructor_id=instructor.id,
        coordinator_id=sample_users['coordinator'].id,
        is_active=True
    )
    db.session.add_all([course, course_2])
    db.session.commit()
    return {"course": course, "course_2": course_2}

@pytest.fixture
def sample_ta_request(app, sample_course, sample_users):
    """Create a sample TARequest with associated response."""
    course = sample_course['course']
    ta_request = TARequest(
        instructor_id=course.instructor_id,
        course_id=course.id,
        status="Pending", is_active=True
    )
    db.session.add(ta_request)
    db.session.flush()
    response = InstructorRequestResponse(
        request_id=ta_request.id,
        r_question_id=1,
        r_responses_details={
            "num_tas": "5", "min_gpa": "3.2",
            "min_grade": "A-", "how_recent": "Within 1 year",
            "academic_level": "Year 4", "has_tad_before": "on",
            "min_rating": "4.2", "preferred_roles": ["Grading", "Office Hours"]
        }
    )
    db.session.add(response)
    db.session.commit()
    return ta_request

@pytest.fixture
def sample_ta_application(app, sample_course, sample_users):
    """Create a sample TAApplication."""
    application = TAApplication(
        student_id=sample_users['student'].id,
        course_id=sample_course['course'].id,
        status="Pending", is_active=True
    )
    db.session.add(application)
    db.session.commit()
    return application

@pytest.fixture
def sample_ta_assignment(app, sample_course, sample_users):
    """Create a sample TAAssignment."""
    assignment = TAAssignment(
        student_id=sample_users['student'].id,
        course_id=sample_course['course'].id,
        scheduler_id=sample_users['coordinator'].id,\n        admin_id=sample_users['admin'].id,
        staff_email=sample_users['instructor'].email,
        assignment_start_date=date(2023, 1, 1),
        assignment_end_date=date(2023, 1, 31),
        lab_section='Lab1', is_active=True, status="Pending"
    )
    db.session.add(assignment)
    db.session.commit()
    return assignment

@pytest.fixture
def sample_ta_review(app, sample_ta_assignment, sample_users, sample_course):
    """Create a sample TAReview."""
    review = TAReview(
        student_id=sample_users['student'].id,
        course_id=sample_course['course'].id,
        ta_assignment_id=sample_ta_assignment.id,
        reviewer_id=sample_users['instructor'].id,
        action="Reviewed", content="Good performance",
        rating=5, is_active=True
    )
    db.session.add(review)
    db.session.commit()
    return review

@pytest.fixture
def sample_lab_schedules(app, sample_course):
    """Create multiple LabSchedule instances."""
    course1 = sample_course['course']
    course2 = sample_course['course_2']
    schedules = [
        LabSchedule(course_id=course1.id, section="001",
                     day_of_week=DayOfWeek.Monday, start_time=time(9, 0),
                     end_time=time(11, 0), term_code="2025W2"),
        LabSchedule(course_id=course1.id, section="002",
                     day_of_week=DayOfWeek.Friday, start_time=time(13, 0),
                     end_time=time(15, 0), term_code="2025W2"),
        LabSchedule(course_id=course2.id, section="001",
                     day_of_week=DayOfWeek.Tuesday, start_time=time(10, 0),
                     end_time=time(12, 0), term_code="2025W2")
    ]
    db.session.add_all(schedules)
    db.session.commit()
    return schedules

@pytest.fixture
def sample_lab_schedule(app, sample_course):
    """Create a single LabSchedule with term setup."""
    term = Term(
        code="2024W1", name="Winter 2024",
        start_date=date(2024, 1, 1), end_date=date(2024, 4, 30),
        is_active=True
    )
    db.session.add(term)
    course = sample_course['course']
    lab = LabSchedule(
        course_id=course.id, section='LabA',
        day_of_week=DayOfWeek.Tuesday, start_time=time(10, 0),
        end_time=time(11, 30), term_code=term.code
    )
    db.session.add(lab)
    db.session.commit()
    return lab

@pytest.fixture
def sample_profile(db_session, sample_users):
    """Create a sample StudentProfile."""
    student = sample_users['student']
    profile = StudentProfile(
        user_id=student.id,
        name=f"{student.firstname} {student.lastname}",
        student_number=student.student_number,
        year_of_study="4th Year",
        program="Computer Science",
        degree="Bachelor's",
        faculty="Faculty of Science"
    )
    db.session.add(profile)
    db.session.commit()
    return profile
