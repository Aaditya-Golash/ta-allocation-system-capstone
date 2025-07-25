import pytest

import base64
from datetime import datetime, date, time
from app.extensions import db

from app import create_app
from app.extensions import db
from app.models import (
    TAAssignment,
    CourseSchedule,
    Course,
    User,
    TAApplication,
    ApplicationStatus,
    DayOfWeek,
    AssignmentStatus
)



@pytest.fixture(autouse=True)
def initialize_database():
    """
    create_app() calls create_database(), which drops/creates
    and then seeds your scheduler user.
    No further setup/teardown needed.
    """
    yield

@pytest.fixture
def auth(client, sample_users):
    schedular = sample_users["coordinator"]
    # Log in as the seeded scheduler (ghi@gmail.com / dummyhash3)
    rv = client.post(
        "/login",
        data={"email": schedular.email, "password": "dummyhash3"},
        follow_redirects=True
    )
    assert rv.status_code == 200
    return client

def test_add_course_success(auth):
    term = f"{date.today().year}W1"
    rv = auth.post(
        "/coordinator/manage-course",
        data={
            "action":         "add_course",
            "course_code":    "COSC999",
            "course_title":   "Test Course",
            "course_term":    term,
            "course_section": "001",
            "course_category":"Computer Science",
            "instructor_id":  ""
        },
        follow_redirects=True
    )
    assert b"Course COSC999 added successfully" in rv.data

    # verify in DB
    with auth.application.app_context():
        c = Course.query.filter_by(course_code="COSC999").one()
        assert c.title   == "Test Course"
        assert c.term    == term
        assert c.section == "001"

def test_add_course_duplicate(auth):
    term = f"{date.today().year}W1"
    # pre‐insert one
    with auth.application.app_context():
        db.session.add(Course(
            course_code="COSC123",
            title="X",
            term=term,
            section="001",
            category="Computer Science"
        ))
        db.session.commit()

    rv = auth.post(
        "/coordinator/manage-course",
        data={
            "action":         "add_course",
            "course_code":    "COSC123",
            "course_title":   "Should Fail",
            "course_term":    term,
            "course_section": "001",
            "course_category":"Computer Science",
            "instructor_id":  ""
        },
        follow_redirects=True
    )
    assert b"This course/section already exists for that term." in rv.data

def test_add_course_bad_prefix(auth):
    term = f"{date.today().year}W1"
    rv = auth.post(
        "/coordinator/manage-course",
        data={
            "action":         "add_course",
            "course_code":    "GEOG101",   # now truly unsupported
            "course_title":   "Nope",
            "course_term":    term,
            "course_section": "001",
            "course_category":"Geography",
            "instructor_id":  ""
        },
        follow_redirects=True
    )
    assert b"Only COSC, DATA, MATH, PHYS or STAT courses are supported." in rv.data

def test_edit_course(auth):
    term = f"{date.today().year}W1"
    with auth.application.app_context():
        c = Course(
            course_code="COSC222",
            title="Old Title",
            term=term,
            section="002",
            category="Computer Science"
        )
        db.session.add(c)
        db.session.commit()
        cid = c.id

    rv = auth.post(
        "/coordinator/manage-course",
        data={
            "action":         "edit_course",
            "course_id":      str(cid),
            "course_code":    "COSC222",
            "course_title":   "New Title",
            "course_term":    term,
            "course_section": "002",
            "course_category":"Computer Science",
            "instructor_id":  ""
        },
        follow_redirects=True
    )
    assert b"Course COSC222 updated successfully." in rv.data

    with auth.application.app_context():
        c2 = Course.query.get(cid)
        assert c2.title == "New Title"

def test_toggle_course(auth):
    term = f"{date.today().year}W1"
    with auth.application.app_context():
        c = Course(
            course_code="COSC333",
            title="ToggleMe",
            term=term,
            section="003",
            category="Computer Science",
            is_active=True
        )
        db.session.add(c)
        db.session.commit()
        cid = c.id

    # deactivate
    rv = auth.post(
        "/coordinator/manage-course",
        data={"action": "toggle_course", "course_id": str(cid)},
        follow_redirects=True
    )
    assert b"has been deactivated" in rv.data

    # reactivate
    rv = auth.post(
        "/coordinator/manage-course",
        data={"action": "toggle_course", "course_id": str(cid)},
        follow_redirects=True
    )
    assert b"has been activated" in rv.data


# Scheduler Tests
# -------------------------------------------------------------------
# Test that GET /coordinator/schedule/<course_id> renders correctly,
# including draggable applicant and available cell.
# -------------------------------------------------------------------
def test_schedule_page_loads(auth, sample_users):
    scheduler = sample_users["coordinator"]
    with auth.application.app_context():
        # create a student and course
        student = User(
            firstname="Test", lastname="Student",
            email="stu@example.com", password="hash", fs_uniquifier="abcd"
        )
        db.session.add(student)
        course = Course(
            course_code="TST100", title="Test Course",
            term=f"{date.today().year}W1", section="001",
            category="Test", instructor_id=scheduler.id
        )
        db.session.add(course)
        db.session.commit()

        # create a TAApplication so student appears in applicants list
        ta_app = TAApplication(
            student_id=student.id,
            course_id=course.id,
            status=ApplicationStatus.Pending,
            application_date=datetime.now(),
            is_active=True
        )
        db.session.add(ta_app)

        # create one schedule slot
        slot = CourseSchedule(
            course_id=course.id,
            day_of_week=DayOfWeek.Wednesday,
            start_time=time(9, 0),
            end_time=time(10, 0)
        )
        db.session.add(slot)
        db.session.commit()

        # capture IDs
        student_id = student.id
        course_id = course.id

    rv = auth.get(f"/coordinator/schedule/{course_id}")
    assert rv.status_code == 200
    html = rv.get_data(as_text=True)
    # student appears as draggable
    assert f'data-id="{student_id}"' in html
    # at least one available cell
    assert 'class="schedule-cell droppable available"' in html

# -------------------------------------------------------------------
# Test that GET /coordinator/schedule/<course_id> with no slots
# yields empty availableSlots list and no “available” cells.
# -------------------------------------------------------------------
def test_schedule_page_no_slots(auth, sample_users):
    scheduler = sample_users["coordinator"]
    with auth.application.app_context():
        course = Course(
            course_code="NOSLOT", title="No Slot Course",
            term=f"{date.today().year}W1", section="001",
            category="Test", instructor_id=scheduler.id
        )
        db.session.add(course)
        # no CourseSchedule entries
        db.session.commit()
        course_id = course.id

    rv = auth.get(f"/coordinator/schedule/{course_id}")
    assert rv.status_code == 200
    html = rv.get_data(as_text=True)
    # availableSlots JS array is empty
    assert 'const availableSlots = []' in html
    # no cells marked available
    assert 'schedule-cell droppable available' not in html

# -------------------------------------------------------------------
# Test that GET /coordinator/schedule/<invalid> returns 404.
# -------------------------------------------------------------------
def test_schedule_invalid_course(auth):
    rv = auth.get("/coordinator/schedule/99999")
    assert rv.status_code == 404

# -------------------------------------------------------------------
# Test that POST /coordinator/schedule/<course_id>/save creates
# TAAssignment rows with correct fields.
# -------------------------------------------------------------------
def test_save_schedule_creates_assignments(auth, sample_users):
    scheduler = sample_users["coordinator"]
    with auth.application.app_context():
        student = User(
            firstname="Alice", lastname="Example",
            email="alice@example.com", password="hash", fs_uniquifier="efgh"
        )
        db.session.add(student)
        course = Course(
            course_code="TST200", title="Another Test",
            term=f"{date.today().year}W1", section="002",
            category="Test", instructor_id=scheduler.id
        )
        db.session.add(course)
        db.session.commit()
        student_id = student.id
        course_id = course.id

    payload = [{"student_id": student_id, "day": 2, "hour": 14}]
    rv = auth.post(f"/coordinator/schedule/{course_id}/save", json=payload)
    assert rv.status_code == 200
    assert rv.get_json().get("success") is True

    with auth.application.app_context():
        rows = TAAssignment.query.filter_by(course_id=course_id, student_id=student_id).all()
        assert len(rows) == 1
        ta = rows[0]
        assert ta.lab_section == "2_14"
        assert ta.scheduler_id == scheduler.id
        assert ta.staff_email == scheduler.email
        assert ta.is_active is True
        assert ta.status == AssignmentStatus.Pending

# -------------------------------------------------------------------
# Test that subsequent saves append new assignments.
# -------------------------------------------------------------------
def test_save_schedule_appends_new_assignments(auth, sample_users):
    scheduler = sample_users["coordinator"]
    with auth.application.app_context():
        # create two students and a course
        s1 = User(firstname="One", lastname="User",
                  email="one@example.com", password="h", fs_uniquifier="1")
        s2 = User(firstname="Two", lastname="User",
                  email="two@example.com", password="h", fs_uniquifier="2")
        db.session.add_all([s1, s2])
        course = Course(
            course_code="TST300", title="Append Test",
            term=f"{date.today().year}W1", section="003",
            category="Test", instructor_id=scheduler.id
        )
        db.session.add(course)
        db.session.commit()
        id1 = s1.id
        id2 = s2.id
        course_id = course.id

    # first save → one assignment
    auth.post(f"/coordinator/schedule/{course_id}/save",
              json=[{"student_id": id1, "day": 0, "hour": 8}])
    with auth.application.app_context():
        rows = TAAssignment.query.filter_by(course_id=course_id).all()
        assert len(rows) == 1
        assert rows[0].student_id == id1

    # second save → new assignment appended
    auth.post(f"/coordinator/schedule/{course_id}/save",
              json=[{"student_id": id2, "day": 1, "hour": 9}])
    with auth.application.app_context():
        rows = (TAAssignment.query
                .filter_by(course_id=course_id)
                .order_by(TAAssignment.id)
                .all())
        assert len(rows) == 2
        assert {rows[0].student_id, rows[1].student_id} == {id1, id2}

# -------------------------------------------------------------------
# Test that POST /coordinator/schedule/<course_id>/save requires
# the scheduler role (returns 403 otherwise).
# -------------------------------------------------------------------
def test_save_schedule_requires_scheduler(client, sample_users):
    student = sample_users["student"]
    client.post(
        "/login",
        data={"email": student.email, "password": "dummyhash1"},
        follow_redirects=True
    )
    rv = client.post("/coordinator/schedule/1/save", json=[])
    assert rv.status_code == 403

# -------------------------------------------------------------------
# Test assign_ta: create, update, and delete flows.
# -------------------------------------------------------------------
def test_assign_ta_crud(auth, sample_users):
    scheduler = sample_users["coordinator"]
    with auth.application.app_context():
        st1 = User(firstname="A", lastname="One",
                   email="a1@example.com", password="h", fs_uniquifier="x")
        st2 = User(firstname="B", lastname="Two",
                   email="b2@example.com", password="h", fs_uniquifier="y")
        db.session.add_all([st1, st2])
        course = Course(
            course_code="TST400", title="AssignTA Test",
            term=f"{date.today().year}W1", section="004",
            category="Test", instructor_id=scheduler.id
        )
        db.session.add(course)
        db.session.commit()
        id1 = st1.id
        id2 = st2.id
        course_id = course.id

    url = f"/coordinator/assignments/{course_id}/assign/lab1"

    # create
    rv = auth.post(url, data={"student_id": id1})
    assert rv.status_code == 302
    with auth.application.app_context():
        a = TAAssignment.query.filter_by(course_id=course_id).one()
        assert a.student_id == id1

    # update
    rv = auth.post(url, data={"student_id": id2})
    assert rv.status_code == 302
    with auth.application.app_context():
        a = TAAssignment.query.filter_by(course_id=course_id).one()
        assert a.student_id == id2

    # delete
    rv = auth.post(url, data={})
    assert rv.status_code == 302
    with auth.application.app_context():
        assert TAAssignment.query.filter_by(course_id=course_id).count() == 0

# -------------------------------------------------------------------
# Test that assign_ta requires scheduler role (403 otherwise).
# -------------------------------------------------------------------
def test_assign_ta_requires_scheduler(client, sample_users):
    student = sample_users["student"]
    client.post(
        "/login",
        data={"email": student.email, "password": "dummyhash1"},
        follow_redirects=True
    )
    rv = client.post("/coordinator/assignments/1/assign/whatever", data={"student_id": 1})
    assert rv.status_code == 403

# -------------------------------------------------------------------
# Test applicant_info returns correct JSON (authorized).
# -------------------------------------------------------------------
def test_applicant_info(auth, sample_users):
    scheduler = sample_users["coordinator"]
    with auth.application.app_context():
        st = User(firstname="Info", lastname="User",
                  email="info@example.com", password="h", fs_uniquifier="z")
        db.session.add(st)
        db.session.commit()
        user_id = st.id

    rv = auth.get(f"/coordinator/applicant/{user_id}")
    assert rv.status_code == 200
    data = rv.get_json()
    assert data["id"] == user_id
    assert "Info User" in data["name"]

# -------------------------------------------------------------------
# Test applicant_info requires scheduler role (403 otherwise).
# -------------------------------------------------------------------
def test_applicant_info_requires_scheduler(client, sample_users):
    student = sample_users["student"]
    client.post(
        "/login",
        data={"email": student.email, "password": "dummyhash1"},
        follow_redirects=True
    )
    rv = client.get("/coordinator/applicant/1")
    assert rv.status_code == 403

#Popup student info testing


# -------------------------------------------------------------------
# Test full profile JSON from new /applicant/details/<user_id> endpoint
# -------------------------------------------------------------------
def test_applicant_info_details_returns_full_profile(auth, sample_users):
    scheduler = sample_users["coordinator"]
    with auth.application.app_context():
        # create a user with explicit profile_picture_data and created_at
        blob = b'\x01\x02\x03'
        u = User(
            firstname="Full", lastname="Profile",
            email="full@example.com", password="h",
            fs_uniquifier="uniquefull",
            student_number="S12345",
            student_program="Engineering",
            student_year="3",
            profile_picture_data=blob,
            created_at=datetime(2020, 1, 1),
            active=True
        )
        db.session.add(u)
        db.session.commit()
        uid = u.id

    rv = auth.get(f"/coordinator/applicant/details/{uid}")
    assert rv.status_code == 200
    data = rv.get_json()

    # basic fields
    assert data["id"] == uid
    assert data["firstname"] == "Full"
    assert data["lastname"] == "Profile"
    assert data["email"] == "full@example.com"
    assert data["student_number"] == "S12345"
    assert data["student_program"] == "Engineering"
    assert data["student_year"] == 3
    assert data["active"] is True
    # created_at isoformat
    assert data["created_at"].startswith("2020-01-01T")
    # profile picture base64
    expected_b64 = base64.b64encode(blob).decode("ascii")
    assert data["profile_picture"] == expected_b64

# -------------------------------------------------------------------
# Test null profile_picture_data yields empty string
# -------------------------------------------------------------------
def test_applicant_info_details_default_picture_empty(auth, sample_users):
    scheduler = sample_users["coordinator"]
    with auth.application.app_context():
        # create a user with no picture
        u = User(
            firstname="NoPic", lastname="User",
            email="nopic@example.com", password="h",
            fs_uniquifier="uniquepic",
            student_number="S67890",
            student_program="Arts",
            student_year="2",
            profile_picture_data=None,
            created_at=datetime(2021, 6, 15),
            active=False
        )
        db.session.add(u)
        db.session.commit()
        uid = u.id

    rv = auth.get(f"/coordinator/applicant/details/{uid}")
    assert rv.status_code == 200
    data = rv.get_json()
    assert data["profile_picture"] == ""

# -------------------------------------------------------------------
# Test invalid user ID returns 404
# -------------------------------------------------------------------
def test_applicant_info_details_invalid_user(auth):
    rv = auth.get("/coordinator/applicant/details/99999")
    assert rv.status_code == 404

# -------------------------------------------------------------------
# Test that applicant details endpoint requires scheduler role
# -------------------------------------------------------------------
def test_applicant_info_details_requires_scheduler(client, sample_users):
    student = sample_users["student"]
    client.post(
        "/login",
        data={"email": student.email, "password": "dummyhash1"},
        follow_redirects=True
    )
    rv = client.get("/coordinator/applicant/details/1")
    assert rv.status_code == 403


def test_dashboard_shows_lab_schedule(auth, sample_lab_schedule):
    response = auth.get('/coordinator/')
    html = response.get_data(as_text=True)
    # print(html)

    assert 'Monday 10:00–12:00' in html or 'Monday 10:00:00–12:00:00' in html
    assert 'Wednesday 14:00–16:00' in html or 'Wednesday 14:00:00–16:00:00' in html


def test_lab_schedules_created(auth, sample_lab_schedules):
    assert len(sample_lab_schedules) == 3

    days = {s.day_of_week for s in sample_lab_schedules}
    sections = {s.section for s in sample_lab_schedules}

    assert DayOfWeek.Monday in days
    assert DayOfWeek.Friday in days
    assert DayOfWeek.Tuesday in days

    assert "001" in sections
    assert "002" in sections
    assert "001" in sections


def test_dashboard_shows_lab_schedule(auth,client, sample_lab_schedules):
    response = auth.get('/coordinator/')
    html = response.get_data(as_text=True)

    assert 'Monday 09:00–11:00' in html or 'Monday 09:00:00–11:00:00' in html
    assert 'Friday 13:00–15:00' in html or 'Friday 13:00:00–15:00:00' in html
    assert 'Tuesday 10:00–12:00' in html or 'Tuesday 10:00:00–12:00:00' in html

