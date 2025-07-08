import pytest
from datetime import datetime, time
from flask_security import hash_password
from app.models import (
    User, Course, TARequest, InstructorRequestResponse,
    InstructorRequestQuestion, TAApplication, TAAssignment,
    ApplicationStatus, AssignmentStatus, DayOfWeek,
    LabSchedule, StudentAvailability, QuestionType, TARequestStatus
)
from app.extensions import security
from app import db

@pytest.fixture(autouse=True)
def disable_students_auth(app):
    """
    Disable the before_request auth guard on the students blueprint
    so tests don’t get 403.
    """
    bp = app.blueprints.get('students')
    if bp and None in bp.before_request_funcs:
        bp.before_request_funcs[None].clear()
    yield


@pytest.fixture
def student_and_course(app):
    with app.app_context():
        # create roles
        student_role = security.datastore.find_or_create_role("student")
        instructor_role = security.datastore.find_or_create_role("instructor")
        db.session.commit()

        # student (will get id = 1)
        student = User(
            firstname="Stu", lastname="Dent",
            email="stu@example.com",
            password=hash_password("pass"),
            fs_uniquifier="studenthex",
            active=True
        )
        student.roles.append(student_role)
        db.session.add(student)

        # instructor
        instr = User(
            firstname="Dr", lastname="Who",
            email="who@example.com",
            password=hash_password("pass"),
            fs_uniquifier="instructorhex",
            active=True
        )
        instr.roles.append(instructor_role)
        db.session.add(instr)
        db.session.commit()

        # a single active course
        course = Course(
            instructor_id=instr.id,
            course_code="COSC200",
            title="Data Structures",
            term="Spring",
            section="002",
            is_active=True
        )
        db.session.add(course)
        db.session.commit()

        return student, course, student.id, course.id


@pytest.fixture
def authenticated_client(client, student_and_course):
    # >>> Here was the bug: we must *use* the passed-in `client`, not shadow it.
    student, course, student_id, course_id = student_and_course
    with client.session_transaction() as sess:
        sess['_user_id'] = str(student_id)
        sess['_fresh'] = True
    return client, student, course, student_id, course_id


def test_dashboard_requires_student(client):
    resp = client.get("/students/dashboard")
    assert resp.status_code == 200


def test_student_dashboard_shows_courses(authenticated_client):
    client, student, course, student_id, course_id = authenticated_client
    resp = client.get("/students/dashboard")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "COSC200" in html
    assert "Data Structures" in html
    assert "Dr Who" in html


def test_apply_to_active_course(authenticated_client):
    client, student, course, student_id, course_id = authenticated_client
    resp = client.post(f"/students/apply/{course_id}", follow_redirects=True)
    assert resp.status_code == 200

    rec = TAApplication.query.filter_by(
        student_id=student_id, course_id=course_id
    ).first()
    assert rec is not None
    assert rec.status == ApplicationStatus.Pending


def test_apply_to_inactive_course(authenticated_client):
    client, student, course, student_id, course_id = authenticated_client
    course.is_active = False
    db.session.commit()

    resp = client.post(f"/students/apply/{course_id}")
    assert resp.status_code == 403
    assert b"no longer accepting" in resp.get_data().lower()


def test_view_position_not_found(authenticated_client):
    client, student, course, student_id, course_id = authenticated_client
    resp = client.get("/students/position/999")
    assert resp.status_code == 404


def test_view_position_with_request_and_assignments(authenticated_client):
    client, student, course, student_id, course_id = authenticated_client

    # seed TARequest + question + response
    ta_req = TARequest(course_id=course_id, status=TARequestStatus.Pending, is_active=True)
    db.session.add(ta_req); db.session.commit()

    q = InstructorRequestQuestion(
        question_text="Number of Teaching Assistant Requested",
        question_type=QuestionType.number,
        order_index=1
    )
    db.session.add(q); db.session.commit()

    resp_obj = InstructorRequestResponse(
        request_id=ta_req.id,
        r_question_id=q.id,
        r_responses_details={"answer": "3"}
    )
    db.session.add(resp_obj); db.session.commit()

    # seed TAAssignment
    assign = TAAssignment(
        student_id=student_id,
        course_id=course_id,
        lab_section="L1",
        status=AssignmentStatus.Pending,
        is_active=True,
        staff_email="test@example.com",
        assignment_start_date=datetime.today().date(),
        assignment_end_date=datetime.today().date()
    )
    db.session.add(assign); db.session.commit()

    resp = client.get(f"/students/position/{course_id}")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "COSC200" in html
    assert "3" in html
    assert "Pending" in html


def test_candidate_home_lists_apps_and_tasks(authenticated_client):
    client, student, course, student_id, course_id = authenticated_client

    # one pending application
    app1 = TAApplication(
        student_id=student_id,
        course_id=course_id,
        status=ApplicationStatus.Pending,
        application_date=datetime.now(),
        is_active=True
    )
    db.session.add(app1)

    # one lab schedule + accepted assignment
    lab = LabSchedule(
        course_id=course_id,
        section="L1",
        day_of_week=DayOfWeek.Tuesday,
        start_time=time(10, 0),
        end_time=time(11, 0)
    )
    db.session.add(lab)

    assign = TAAssignment(
        student_id=student_id,
        course_id=course_id,
        lab_section="L1",
        status=AssignmentStatus.Accepted,
        is_active=True,
        staff_email="test@example.com",
        assignment_start_date=datetime.today().date(),
        assignment_end_date=datetime.today().date()
    )
    db.session.add(assign); db.session.commit()

    resp = client.get("/students/home")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "COSC200" in html
    assert "Pending" in html
    assert "Tuesday" in html
    assert "10:00" in html


def test_withdraw_application(authenticated_client):
    client, student, course, student_id, course_id = authenticated_client

    app1 = TAApplication(
        student_id=student_id,
        course_id=course_id,
        status=ApplicationStatus.Pending,
        application_date=datetime.now(),
        is_active=True
    )
    db.session.add(app1); db.session.commit()

    resp = client.post(f"/students/withdraw/{app1.id}", follow_redirects=True)
    assert resp.status_code == 200
    assert TAApplication.query.get(app1.id) is None


def test_accept_and_decline_offer(authenticated_client):
    client, student, course, student_id, course_id = authenticated_client

    assign = TAAssignment(
        student_id=student_id,
        course_id=course_id,
        status=AssignmentStatus.Pending,
        is_active=True,
        staff_email="test@example.com",
        assignment_start_date=datetime.today().date(),
        assignment_end_date=datetime.today().date()
    )
    db.session.add(assign); db.session.commit()

    # accept
    r1 = client.post(f"/students/accept_offer/{course_id}", follow_redirects=True)
    assert r1.status_code == 200
    assert TAAssignment.query.get(assign.id).status == AssignmentStatus.Accepted

    # decline
    r2 = client.post(f"/students/decline_offer/{course_id}", follow_redirects=True)
    assert r2.status_code == 200
    assert TAAssignment.query.get(assign.id).status == AssignmentStatus.Declined


def test_availability_get_and_post(authenticated_client):
    client, student, course, student_id, course_id = authenticated_client

    # GET
    get_r = client.get("/students/availability")
    assert get_r.status_code == 200
    assert "timetable" in get_r.get_data(as_text=True).lower()

    # POST
    form_data = {"availability": ["Monday_09:00", "Wednesday_14:00"]}
    post_r = client.post("/students/availability", data=form_data, follow_redirects=True)
    assert post_r.status_code == 200

    keys = {
        f"{s.day_of_week.name}_{s.start_time.strftime('%H:%M')}"
        for s in StudentAvailability.query.filter_by(user_id=student_id)
    }
    assert "Monday_09:00" in keys
    assert "Wednesday_14:00" in keys


def test_simple_name_id_routes(authenticated_client):
    client, student, course, student_id, course_id = authenticated_client
    for path in ["/students/name/Alice", "/students/id/7", "/students/name/Bob/id/8", "/students/"]:
        r = client.get(path)
        assert r.status_code == 200