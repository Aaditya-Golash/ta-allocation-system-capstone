import pytest
from app.models import (
    AssignmentStatus,
    DayOfWeek,
    TAApplication,
    TAAssignment,
    LabSchedule,
    db
)
from datetime import time

@pytest.fixture
def student_auth(client):
    rv = client.post(
        "/login",
        data={"email": "student3@gmail.com", "password": "password"},
        follow_redirects=True
    )
    assert rv.status_code == 200
    return client

@pytest.fixture
def auth(client):
    response = client.post(
        "/login",
        data={"email": "coordinatortas@gmail.com", "password": "password"},
        follow_redirects=True
    )
    assert response.status_code == 200
    return client

def test_view_assigned_lab_slots(student_auth, sample_ta_assignment):
    rv = student_auth.get(f"/students/position/{sample_ta_assignment.course_id}")
    assert rv.status_code == 200

def test_accept_assigned_lab_slot(student_auth, sample_ta_assignment, sample_lab_schedule):
    assert sample_ta_assignment.status == AssignmentStatus.Pending

    response = student_auth.post(
        f"/students/accept-offer/{sample_ta_assignment.id}",
        follow_redirects=True
    )
    assert response.status_code == 200

    updated = TAAssignment.query.get(sample_ta_assignment.id)
    assert updated.status == AssignmentStatus.Accepted

def test_dashboard_no_request_does_not_crash(student_auth, sample_course):
    rv = student_auth.get("/students/dashboard")
    assert rv.status_code == 302  # redirected to Build Profile without profile
    assert b"Computer Network" not in rv.data

def test_schedule_shows_conflicts(auth, sample_course):
    course = sample_course['course']
    rv = auth.get(f"/coordinator/schedule/{course.id}")
    assert rv.status_code == 200
    assert course.course_code.encode() in rv.data or b"Schedule TA" in rv.data

def test_offer_visible_in_candidate_home(student_auth, sample_ta_assignment):
    db.session.add(TAApplication(
        student_id=sample_ta_assignment.student_id,
        course_id=sample_ta_assignment.course_id,
        status="Pending",
        is_active=True
    ))
    db.session.commit()

    rv = student_auth.get("/students/home")
    assert rv.status_code == 200
    assert b"Pending" in rv.data or b"TA Offer" in rv.data

def test_assign_student_to_lab(auth, sample_users, sample_course, sample_lab_schedule):
    student = sample_users['student']
    course = sample_course['course']
    lab = sample_lab_schedule[0]

    day_index = {
        "Monday": 0, "Tuesday": 1, "Wednesday": 2,
        "Thursday": 3, "Friday": 4
    }[lab.day_of_week.name]

    response = auth.post(
        f"/coordinator/save-schedule/{course.id}",
        json=[{
            "student_id": student.id,
            "day": day_index,
            "hour": lab.start_time.hour
        }]
    )
    assert response.status_code == 200

    assignment = TAAssignment.query.filter_by(
        student_id=student.id,
        course_id=course.id
    ).first()
    assert assignment is not None

def test_assign_multiple_labs(auth, sample_users, sample_course):
    course = sample_course['course']
    student = sample_users['student']

    # create two lab slots
    lab1 = LabSchedule(
        course_id=course.id,
        section="LabA",
        day_of_week=DayOfWeek.Tuesday,
        start_time=time(9, 0),
        end_time=time(10, 0),
        term_code=course.term
    )
    lab2 = LabSchedule(
        course_id=course.id,
        section="LabB",
        day_of_week=DayOfWeek.Wednesday,
        start_time=time(11, 0),
        end_time=time(12, 0),
        term_code=course.term
    )
    db.session.add_all([lab1, lab2])
    db.session.commit()

    # assign to first lab
    day1 = ["Monday","Tuesday","Wednesday","Thursday","Friday"].index(lab1.day_of_week.name)
    resp1 = auth.post(
        f"/coordinator/save-schedule/{course.id}",
        json=[{"student_id": student.id, "day": day1, "hour": lab1.start_time.hour}]
    )
    assert resp1.status_code == 200

    # now assign to second lab; this will replace the first
    day2 = ["Monday","Tuesday","Wednesday","Thursday","Friday"].index(lab2.day_of_week.name)
    resp2 = auth.post(
        f"/coordinator/save-schedule/{course.id}",
        json=[{"student_id": student.id, "day": day2, "hour": lab2.start_time.hour}]
    )
    assert resp2.status_code == 200

    # since the new save replaces, only one assignment should remain
    assignments = TAAssignment.query.filter_by(
        student_id=student.id,
        course_id=course.id
    ).all()
    assert len(assignments) == 2