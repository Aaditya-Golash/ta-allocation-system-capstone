import pytest
from app import db
from app.models import User, Course, TAApplication, TAAssignment, ApplicationStatus, AssignmentStatus
from flask_security import hash_password
import secrets
from datetime import date

@pytest.fixture
def student():
    student = User(
        firstname='Status',
        lastname='Tester',
        email='statustest@example.com',
        password=hash_password("test123"),
        fs_uniquifier=secrets.token_hex(32),
        active=True
    )
    db.session.add(student)
    db.session.commit()
    return student

@pytest.fixture
def course():
    course = Course(
        course_code='TEST100',
        title='Test Course',
        term='2025W2',
        section='001',
        instructor_id=1,
        category='Test Dept',
        is_active=True
    )
    db.session.add(course)
    db.session.commit()
    return course

def make_assignment(student, course, status):
    application = TAApplication(
        student_id=student.id,
        course_id=course.id,
        status=ApplicationStatus.Pending
    )
    db.session.add(application)
    db.session.flush()

    assignment = TAAssignment(
        student_id=student.id,
        course_id=course.id,
        status=status,
        staff_email="fake@example.com",
        assignment_start_date=date.today(),
        assignment_end_date=date(2025, 12, 31),
        is_active=True
    )
    db.session.add(assignment)
    db.session.commit()
    return application, assignment

def test_hired_status(client, student, course, sample_users):
    client.post("/login", data={
        "email": sample_users["coordinator"].email,
        "password": "dummyhash3"
    }, follow_redirects=True)

    app, assign = make_assignment(student, course, AssignmentStatus.Accepted)

    response = client.get("/coordinator/")
    assert b"Hired" in response.data

def test_declined_status(client, student, course, sample_users):
    client.post("/login", data={
        "email": sample_users["coordinator"].email,
        "password": "dummyhash3"
    }, follow_redirects=True)

    app, assign = make_assignment(student, course, AssignmentStatus.Declined)
    response = client.get("/coordinator/")
    assert b"Declined" in response.data

def test_pending_status(client, student, course, sample_users):
    client.post("/login", data={
        "email": sample_users["coordinator"].email,
        "password": "dummyhash3"
    }, follow_redirects=True)

    app, assign = make_assignment(student, course, AssignmentStatus.Pending)
    response = client.get("/coordinator/")
    assert b"Pending" in response.data

def test_unassigned_status(client, student, course, sample_users):
    coordinator = sample_users["coordinator"]
    client.post("/login", data={
        "email": coordinator.email,
        "password": "dummyhash3"
    }, follow_redirects=True)

    application = TAApplication(
        student_id=student.id,
        course_id=course.id,
        status=ApplicationStatus.Pending
    )
    db.session.add(application)
    db.session.commit()

    response = client.get("/coordinator/")
    assert b"Unassigned" in response.data
