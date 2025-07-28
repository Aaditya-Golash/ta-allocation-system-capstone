import pytest
from app.models import AssignmentStatus, TAAssignment, db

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

def test_accept_assigned_lab_slot(student_auth, sample_ta_assignment):
    assert sample_ta_assignment.status == AssignmentStatus.Pending

    response = student_auth.post(
        f"/students/accept-offer/{sample_ta_assignment.id}",
        follow_redirects=True
    )

    assert response.status_code == 200
    updated = TAAssignment.query.get(sample_ta_assignment.id)
    assert updated.status == AssignmentStatus.Accepted

def test_dashboard_no_request_does_not_crash(student_auth, sample_course):
    course_2 = sample_course["course_2"]
    rv = student_auth.get("/students/dashboard")
    assert rv.status_code == 200
    assert b"Computer Network" not in rv.data


def test_schedule_shows_conflicts(auth, sample_course):
    course = sample_course['course']
    rv = auth.get(f"/coordinator/schedule/{course.id}")
    assert rv.status_code == 200
    assert course.course_code.encode() in rv.data or b"Schedule TA" in rv.data


from app.models import TAApplication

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


