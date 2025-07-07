import pytest
import secrets
from datetime import date, time
from flask_security import hash_password
from app import create_app, db
from app.models import (
    User, Role, Course, TARequest, InstructorRequestResponse,
    TAApplication, TAAssignment, LabSchedule, CourseSchedule,
    ApplicationStatus, AssignmentStatus, DayOfWeek
)
from flask_login import login_user
from app.extensions import security

@pytest.fixture
def app():
    app = create_app({
        "TESTING": True,
        "WTF_CSRF_ENABLED": False,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "SECURITY_PASSWORD_SALT": "testsalt",
    })
    with app.app_context():
        db.create_all()

        # create roles
        scheduler_role = security.datastore.find_or_create_role("scheduler")
        student_role   = security.datastore.find_or_create_role("student")
        db.session.add_all([scheduler_role, instructor_role, student_role])
        db.session.commit()

        # seed a scheduler user and log them in
        sched = User(
            firstname="Scheduler",
            lastname="One",
            email="sched@example.com",
            password=hash_password("pass"),
            fs_uniquifier=secrets.token_hex(16),
            active=True
        )
        sched.roles.append(scheduler_role)
        db.session.add(sched)
        db.session.commit()

        # helper to bypass login_required
        @app.test_request_context()
        def _login():
            login_user(sched)
        _login()

        yield app

        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def instructor_and_course(app):
    # seed an instructor and a course
    instr = User(
        firstname="Dr",
        lastname="Smith",
        email="smith@example.com",
        password=hash_password("pass"),
        fs_uniquifier=secrets.token_hex(16),
        active=True
    )
    instr.roles.append(app.extensions['security'].datastore.find_or_create_role("instructor"))
    db.session.add(instr)
    db.session.commit()

    course = Course(
        instructor_id=instr.id,
        course_code="COSC100",
        title="Intro",
        term="Fall",
        section="001",
        is_active=True,
    )
    db.session.add(course)
    db.session.commit()
    return instr, course

def test_dashboard_requires_scheduler(client, app):
    # log out scheduler and try unauthenticated
    client.get("/logout", follow_redirects=True)
    resp = client.get("/coordinator/")
    assert resp.status_code == 403

def test_dashboard_shows_courses_and_counts(client, instructor_and_course):
    instr, course = instructor_and_course

    # create a TA request and one assignment
    ta_req = TARequest(course_id=course.id, status="Pending", is_active=True)
    db.session.add(ta_req)
    db.session.commit()

    # assignment (accepted)
    assign = TAAssignment(
        course_id=course.id,
        lab_section="L1",
        student_id=None,
        scheduler_id=None,
        staff_email="",
        assignment_start_date=date.today(),
        assignment_end_date=date(2025,12,31),
        is_active=True,
        auto_expire=False,
        expired_by_admin=False,
        status=AssignmentStatus.Accepted.value
    )
    db.session.add(assign)
    db.session.commit()

    resp = client.get("/coordinator/")
    assert resp.status_code == 200
    data = resp.get_data(as_text=True)
    # should see course code and Pending status
    assert "COSC100" in data
    assert "Pending" in data

def test_view_assignment_details(client, instructor_and_course):
    instr, course = instructor_and_course

    # seed a TARequest + responses
    ta_req = TARequest(course_id=course.id, status="In Progress", is_active=True)
    db.session.add(ta_req)
    db.session.commit()

    q_resp = InstructorRequestResponse(
        request_id=ta_req.id,
        r_question_id=1,
        r_responses_details={"answer": "2"}
    )
    db.session.add(q_resp)

    # seed one lab section
    lab = LabSchedule(course_id=course.id, day_of_week=DayOfWeek.Monday, start_time=time(9,0), end_time=time(11,0))
    db.session.add(lab)
    db.session.commit()

    resp = client.get(f"/coordinator/assignments/{course.id}")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "assignment_details" in html or "Candidates" in html

def test_assign_and_unassign_ta(client, instructor_and_course):
    _, course = instructor_and_course

    # POST without student_id should delete existing
    # first create an assignment
    assign = TAAssignment(course_id=course.id, lab_section="L1", student_id="123", status="Pending", is_active=True)
    db.session.add(assign)
    db.session.commit()

    resp = client.post(f"/coordinator/assignments/{course.id}/assign/L1", data={}, follow_redirects=True)
    assert resp.status_code == 200
    # now no assignment exists
    assert TAAssignment.query.filter_by(course_id=course.id, lab_section="L1").first() is None

    # now assign a new TA
    resp = client.post(
        f"/coordinator/assignments/{course.id}/assign/L1",
        data={"student_id": "555"},
        follow_redirects=True
    )
    assert resp.status_code == 200
    a = TAAssignment.query.filter_by(course_id=course.id, lab_section="L1").first()
    assert a.student_id == 555

def test_applicant_info_json(client, instructor_and_course):
    instr, _ = instructor_and_course
    resp = client.get(f"/coordinator/applicant/{instr.id}")
    assert resp.status_code == 200
    assert resp.is_json
    payload = resp.get_json()
    assert payload["id"] == instr.id
    assert "Scheduler One" in payload["name"]