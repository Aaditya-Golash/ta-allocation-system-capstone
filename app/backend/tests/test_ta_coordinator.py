import pytest
from datetime import date, time
from flask_security import hash_password
from flask_login import login_user
from app import db
from app.models import (
    User, Course, TARequest, InstructorRequestQuestion, InstructorRequestResponse,
    TAAssignment, LabSchedule, DayOfWeek, AssignmentStatus, TARequestStatus
)
from app.extensions import security

@pytest.fixture
def instructor_and_course(app, client):
    # create instructor
    instr = User(
        firstname="Dr",
        lastname="Smith",
        email="smith@example.com",
        password=hash_password("pass"),
        fs_uniquifier="instructorhex",
        active=True
    )
    instr.roles.append(security.datastore.find_or_create_role("instructor"))
    db.session.add(instr)
    db.session.commit()

    # create course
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

    # log in as instructor
    with app.test_request_context():
        login_user(instr)

    return instr, course

def test_dashboard_requires_scheduler(client):
    client.get("/logout", follow_redirects=True)
    resp = client.get("/coordinator/")
    assert resp.status_code == 403

def test_dashboard_shows_courses_and_counts(client, instructor_and_course):
    instr, course = instructor_and_course

    # seed a TARequest with correct enum
    ta_req = TARequest(
        course_id=course.id,
        status=TARequestStatus.Pending.value,
        is_active=True
    )
    db.session.add(ta_req)
    db.session.commit()

    # seed an assignment with all required fields
    assign = TAAssignment(
        course_id=course.id,
        lab_section="L1",
        student_id=None,
        scheduler_id=None,
        staff_email="",
        assignment_start_date=date.today(),
        assignment_end_date=date(2025, 12, 31),
        is_active=True,
        auto_expire=False,
        expired_by_admin=False,
        status=AssignmentStatus.Accepted.value
    )
    db.session.add(assign)
    db.session.commit()

    resp = client.get("/coordinator/")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "COSC100" in html
    assert "Pending" in html

def test_view_assignment_details(client, instructor_and_course):
    instr, course = instructor_and_course

    # seed request
    ta_req = TARequest(
        course_id=course.id,
        status=TARequestStatus.InProgress.value,
        is_active=True
    )
    db.session.add(ta_req)
    db.session.commit()

    # seed a question (needs question_type)
    q = InstructorRequestQuestion(
        question_text="How many TAs?",
        question_type="number"
    )
    db.session.add(q)
    db.session.commit()

    # seed a response
    resp_obj = InstructorRequestResponse(
        request_id=ta_req.id,
        r_question_id=q.id,
        r_responses_details={"answer": "2"}
    )
    db.session.add(resp_obj)

    # seed one lab section
    lab = LabSchedule(
        course_id=course.id,
        day_of_week=DayOfWeek.Monday,
        start_time=time(9, 0),
        end_time=time(11, 0)
    )
    db.session.add(lab)
    db.session.commit()

    resp = client.get(f"/coordinator/assignments/{course.id}")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "assignment_details" in html or "Candidates" in html

def test_assign_and_unassign_ta(client, instructor_and_course):
    _, course = instructor_and_course

    # create an assignment to unassign (with all required fields)
    assign = TAAssignment(
        course_id=course.id,
        lab_section="L1",
        student_id=123,
        scheduler_id=None,
        staff_email="",
        assignment_start_date=date.today(),
        assignment_end_date=date.today(),
        is_active=True,
        auto_expire=False,
        expired_by_admin=False,
        status=AssignmentStatus.Pending.value
    )
    db.session.add(assign)
    db.session.commit()

    # unassign
    resp = client.post(
        f"/coordinator/assignments/{course.id}/assign/L1",
        data={}, follow_redirects=True
    )
    assert resp.status_code == 200
    assert TAAssignment.query.filter_by(course_id=course.id, lab_section="L1").first() is None

    # assign a new TA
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
    # now shows the admin name "Scheduler One"
    assert "Scheduler One" in payload["name"]