import pytest
import secrets
from datetime import datetime, time, timedelta
from flask_security import hash_password
from flask_login import login_user
from app import create_app, db
from app.models import (
    User, Role, Course, TARequest, InstructorRequestResponse,
    InstructorRequestQuestion, TAApplication, TAAssignment,
    ApplicationStatus, AssignmentStatus, DayOfWeek,
    LabSchedule, StudentAvailability
)

@pytest.fixture
def app():
    app = create_app({
        "TESTING": True,
        "WTF_CSRF_ENABLED": False,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
    })
    with app.app_context():
        db.create_all()

        # create roles
        student_role = Role(name="student")
        instructor_role = Role(name="instructor")
        db.session.add_all([student_role, instructor_role])
        db.session.commit()

        # seed a student user and log them in
        student = User(
            firstname="Stu",
            lastname="Dent",
            email="stu@example.com",
            password=hash_password("pass"),
            fs_uniquifier=secrets.token_hex(16),
            active=True
        )
        student.roles.append(student_role)
        db.session.add(student)

        # seed an instructor & course for dashboard listings
        instr = User(
            firstname="Dr",
            lastname="Who",
            email="who@example.com",
            password=hash_password("pass"),
            fs_uniquifier=secrets.token_hex(16),
            active=True
        )
        instr.roles.append(instructor_role)
        db.session.add(instr)
        db.session.commit()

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

        # login the student for each request
        @app.test_request_context()
        def _login():
            login_user(student)
        _login()

        yield app

        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

def test_dashboard_requires_student(client):
    # logout by clearing session
    client.get("/logout", follow_redirects=True)
    resp = client.get("/students/dashboard")
    assert resp.status_code == 403

def test_student_dashboard_shows_courses(client):
    resp = client.get("/students/dashboard")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "COSC200" in html
    assert "Data Structures" in html
    assert "Dr Who" in html

def test_apply_to_active_course(client):
    # applying to existing active course
    resp = client.post("/students/apply/1", follow_redirects=True)
    assert resp.status_code == 200
    # ensure application record created
    app_record = TAApplication.query.filter_by(course_id=1).first()
    assert app_record is not None
    assert app_record.status == "Pending"

def test_apply_to_inactive_course(client):
    # mark course inactive
    course = Course.query.get(1)
    course.is_active = False
    db.session.commit()

    resp = client.post("/students/apply/1")
    assert resp.status_code == 403
    assert b"no longer accepting" in resp.get_data()

def test_view_position_not_found(client):
    resp = client.get("/students/position/999")
    assert resp.status_code == 404

def test_view_position_with_request_and_assignments(client):
    # create TARequest and response
    ta_req = TARequest(course_id=1, status="Pending", is_active=True)
    db.session.add(ta_req)
    db.session.commit()

    # seed question
    q = InstructorRequestQuestion(question_text="Number of Teaching Assistant Requested")
    db.session.add(q)
    db.session.commit()

    resp = InstructorRequestResponse(
        request_id=ta_req.id,
        r_question_id=q.id,
        r_responses_details={"answer": "3"}
    )
    db.session.add(resp)
    db.session.commit()

    # create assignment
    assign = TAAssignment(
        student_id=1, course_id=1, lab_section="L1",
        status=AssignmentStatus.Pending.value, is_active=True
    )
    db.session.add(assign)
    db.session.commit()

    resp = client.get("/students/position/1")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "COSC200" in html
    assert "3" in html  # mapped answer shows up
    assert "Pending" in html

def test_candidate_home_lists_apps_and_tasks(client):
    # create one pending application
    app1 = TAApplication(
        student_id=1, course_id=1,
        status=ApplicationStatus.Pending,
        application_date=datetime.now(),
        is_active=True
    )
    db.session.add(app1)

    # create a lab schedule and an assignment
    lab = LabSchedule(
        course_id=1, section="L1",
        day_of_week=DayOfWeek.Tuesday,
        start_time=time(10,0), end_time=time(11,0)
    )
    db.session.add(lab)
    assign = TAAssignment(
        student_id=1, course_id=1,
        lab_section="L1", status=AssignmentStatus.Accepted.value,
        is_active=True
    )
    db.session.add(assign)
    db.session.commit()

    resp = client.get("/students/home")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "COSC200" in html
    assert "Pending" in html
    assert "Tuesday" in html
    assert "10:00" in html

def test_withdraw_application(client):
    # seed an application
    app1 = TAApplication(student_id=1, course_id=1, status="Pending", application_date=datetime.now())
    db.session.add(app1)
    db.session.commit()

    resp = client.post(f"/students/withdraw/{app1.id}", follow_redirects=True)
    assert resp.status_code == 200
    assert TAApplication.query.get(app1.id) is None

def test_accept_and_decline_offer(client):
    # seed an assignment
    assign = TAAssignment(student_id=1, course_id=1, status=AssignmentStatus.Pending.value)
    db.session.add(assign)
    db.session.commit()

    # accept
    resp = client.post("/students/accept_offer/1", follow_redirects=True)
    assert resp.status_code == 200
    assert TAAssignment.query.get(assign.id).status == "Accepted"

    # decline
    resp = client.post("/students/decline_offer/1", follow_redirects=True)
    assert resp.status_code == 200
    assert TAAssignment.query.get(assign.id).status == "Declined"

def test_availability_get_and_post(client):
    # GET shows empty initially
    resp = client.get("/students/availability")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "timetable" in html.lower()

    # POST select two slots
    form_data = {
        "availability": ["Monday_09:00", "Wednesday_14:00"]
    }
    resp = client.post("/students/availability", data=form_data, follow_redirects=True)
    assert resp.status_code == 200
    slots = StudentAvailability.query.filter_by(user_id=1).all()
    keys = {f"{s.day_of_week.name}_{s.start_time.strftime('%H:%M')}" for s in slots}
    assert "Monday_09:00" in keys
    assert "Wednesday_14:00" in keys

def test_simple_name_id_routes(client):
    # these just render the dashboard template
    for path in ["/students/name/Alice", "/students/id/7", "/students/name/Bob/id/8", "/students/"]:
        resp = client.get(path)
        assert resp.status_code == 200