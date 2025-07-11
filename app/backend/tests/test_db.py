import pytest
from flask import Flask
from datetime import date
from app import db, create_app
from app.models import User, Course, TAAssignment, TAApplication, StudentProfile, Date, AssignmentStatus, ApplicationStatus


@pytest.fixture
def app():
    app = create_app({
        "TESTING": True,
        "WTF_CSRF_ENABLED": False,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"
    })
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture(scope="function")
def db_session(app):
    with app.app_context():
        yield db.session


def test_user_creation(db_session):
    user = User(
        firstname="Alice",
        lastname="Smith",
        email="alice@example.com",
        password="hashed_pw",
        fs_uniquifier="unique123",
        student_program="Math",
        student_year=3
    )
    db_session.add(user)
    db_session.commit()
    fetched = User.query.filter_by(email="alice@example.com").first() is not None
    assert fetched is not None


def test_user_is_active_default(db_session):
    user = User(
        email="active@example.com",
        firstname="Active",
        lastname="User",
        password="pw",
        fs_uniquifier="fsu5"
    )
    db_session.add(user)
    db_session.commit()

    fetched = User.query.filter_by(email="active@example.com").first()
    assert fetched.is_active is True


def test_course_unique_constraint(db_session):
    course1 = Course(course_code="CPSC 100", section="001", term="W2025")
    course2 = Course(course_code="CPSC 100", section="001", term="W2025")
    db_session.add(course1)
    db_session.commit()

    with pytest.raises(Exception) as exc_info:
        db_session.add(course2)
        db_session.commit()
    assert "UNIQUE constraint failed" in str(exc_info.value)

    db_session.rollback()

    fetched = Course.query.filter_by(course_code="CPSC 100", section="001", term="W2025").first()
    count = Course.query.filter_by(course_code="CPSC 100", section="001", term="W2025").count()
    assert fetched is not None
    assert count == 1


def test_ta_assignment_status_default(db_session):
    student = User(email="student@example.com", firstname="Stu", lastname="Dent", password="pw", fs_uniquifier="fsu1")
    course = Course(course_code="CPSC 100", section="001", term="W2025")
    db_session.add_all([student, course])
    db_session.commit()

    assignment = TAAssignment(
        student_id=student.id,
        course_id=course.id,
        staff_email="staff@ubc.ca",
        assignment_start_date=date(2025, 1, 10),
        assignment_end_date=date(2025, 4, 10),
    )
    db_session.add(assignment)
    db_session.commit()
    fetched = TAAssignment.query.filter_by(student_id=student.id, course_id=course.id).first() is not None
    assert fetched is not None
    assert assignment.status == AssignmentStatus.Pending


def test_ta_assignment_relationships(db_session):
    student = User(email="student@example.com", firstname="Jane", lastname="Doe", password="pw", fs_uniquifier="fsu4")
    course = Course(course_code="PHYS 101", section="001", term="W2025")
    db_session.add_all([student, course])
    db_session.commit()

    assignment = TAAssignment(
        student_id=student.id,
        course_id=course.id,
        staff_email="staff@ubc.ca",
        assignment_start_date=date(2025, 1, 1),
        assignment_end_date=date(2025, 5, 1),
    )
    db_session.add(assignment)
    db_session.commit()

    fetched = TAAssignment.query.filter_by(student_id=student.id, course_id=course.id).first()
    assert fetched.course.course_code == "PHYS 101"
    assert fetched.student.email == "student@example.com"


def test_application_status_default(db_session):
    student = User(email="student2@example.com", firstname="Sam", lastname="Smith", password="pw", fs_uniquifier="fsu2")
    course = Course(course_code="MATH 200", section="001", term="W2025")
    db_session.add_all([student, course])
    db_session.commit()

    application = TAApplication(student_id=student.id, course_id=course.id)
    db_session.add(application)
    db_session.commit()
    fetched = TAApplication.query.filter_by(student_id=student.id, course_id=course.id).first() is not None
    assert fetched is not None
    assert application.status == ApplicationStatus.Pending


def test_ta_application_relationships(db_session):
    student = User(email="student5@example.com", firstname="Rel", lastname="App", password="pw", fs_uniquifier="fsu6")
    course = Course(course_code="STAT 200", section="002", term="W2025")
    db_session.add_all([student, course])
    db_session.commit()

    app = TAApplication(student_id=student.id, course_id=course.id)
    db_session.add(app)
    db_session.commit()

    fetched = TAApplication.query.filter_by(student_id=student.id, course_id=course.id).first()
    assert fetched.course.course_code == "STAT 200"
    assert fetched.student.firstname == "Rel"


def test_student_profile_linked(db_session):
    student = User(email="student3@example.com", firstname="J", lastname="Doe", password="pw", fs_uniquifier="fsu3")
    profile = StudentProfile(user=student, ta_experience={}, skill={}, course_pref={}, application_info={})
    db_session.add(profile)
    db_session.commit()

    fetched_profile = StudentProfile.query.filter_by(user_id=student.id).first()
    assert fetched_profile is not None
    assert fetched_profile.user.email == "student3@example.com"


def test_date_unique_constraint(db_session):
    date1 = Date(name="Term 1", year=2025, session="Winter", term="W1")
    date2 = Date(name="Term 2", year=2025, session="Winter", term="W1")
    db_session.add(date1)
    db_session.commit()
    with pytest.raises(Exception) as exc_info:
        db_session.add(date2)
        db_session.commit()
    assert "UNIQUE constraint failed" in str(exc_info.value)

    db_session.rollback()

    fetched = Date.query.filter_by(name="Term 1").first()
    count = Date.query.filter_by(name="Term 1").count()
    assert fetched is not None
    assert fetched.year == 2025
    assert count == 1


def test_date_insert_and_query(db_session):
    # Insert
    test_date = Date(
        name="Test Semester",
        academic_start=date(2025, 1, 1),
        academic_end=date(2025, 4, 30),
        application_start=date(2024, 11, 1),
        application_end=date(2024, 12, 15),
        coordinator_id=None,
    )
    db_session.add(test_date)
    db_session.commit()

    fetched = Date.query.filter_by(name="Test Semester").first()
    assert fetched is not None
    assert fetched.name == "Test Semester"
    assert fetched.academic_start == date(2025, 1, 1)
