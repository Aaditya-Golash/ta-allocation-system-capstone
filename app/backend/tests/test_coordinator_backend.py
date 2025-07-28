import pytest
from datetime import date
from app.extensions import db
from app.models import Course, DayOfWeek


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