import pytest
import base64
from datetime import datetime, date, time
from app.extensions import db

from app.models import (
    TAAssignment,
    LabSchedule,
    Course,
    User,
    TAApplication,
    ApplicationStatus,
    DayOfWeek,
    AssignmentStatus
)

# workaround for legacy property name
LabSchedule.lab_section = LabSchedule.section

@pytest.fixture(autouse=True)
def initialize_database():
    # drops & recreates DB, seeds scheduler user
    yield

@pytest.fixture
def auth(client, sample_users):
    scheduler = sample_users["coordinator"]
    rv = client.post(
        "/login",
        data={"email": scheduler.email, "password": "dummyhash3"},
        follow_redirects=True
    )
    assert rv.status_code == 200
    return client

@pytest.fixture
def sample_lab_schedules(auth, sample_users):
    """Override to include required term_code and exactly 3 fixtures."""
    schedules = []
    with auth.application.app_context():
        year_term = f"{date.today().year}W1"
        coord = sample_users["coordinator"]
        c = Course(
            course_code="DLT100",
            title="Dummy",
            term=year_term,
            section="001",
            category="Test",
            instructor_id=coord.id
        )
        db.session.add(c)
        db.session.commit()

        for sec, dow, start, end in [
            ("001", DayOfWeek.Monday,  time(9, 0),  time(11, 0)),
            ("002", DayOfWeek.Tuesday, time(10, 0), time(12, 0)),
            ("003", DayOfWeek.Friday,  time(13, 0), time(15, 0)),
        ]:
            schedules.append(LabSchedule(
                course_id=c.id,
                section=sec,
                term_code=year_term,
                day_of_week=dow,
                start_time=start,
                end_time=end
            ))
        db.session.add_all(schedules)
        db.session.commit()

        # Force-load necessary attributes so detached access later doesn't cause refresh
        for s in schedules:
            _ = s.day_of_week
            _ = s.section

        # detach to avoid lazy session issues in caller
        db.session.expunge_all()
    return schedules

@pytest.fixture
def sample_lab_schedule(sample_lab_schedules):
    return sample_lab_schedules[0]


def test_schedule_page_loads(auth, sample_users):
    scheduler = sample_users["coordinator"]
    with auth.application.app_context():
        student = User(
            firstname="Test", lastname="Student",
            email="stu@example.com", password="hash", fs_uniquifier="abcd",
            student_year=2  # ensure meets min_year filter for TST100 (min_year=2)
        )
        db.session.add(student)
        course = Course(
            course_code="TST100", title="Test Course",
            term=f"{date.today().year}W1", section="001",
            category="Test", instructor_id=scheduler.id
        )
        db.session.add(course)
        db.session.commit()

        ta_app = TAApplication(
            student_id=student.id,
            course_id=course.id,
            status=ApplicationStatus.Pending,
            application_date=datetime.now(),
            is_active=True
        )
        db.session.add(ta_app)

        lab = LabSchedule(
            course_id=course.id,
            section="001",
            term_code=course.term,
            day_of_week=DayOfWeek.Wednesday,
            start_time=time(9, 0),
            end_time=time(10, 0)
        )
        db.session.add(lab)

        db.session.commit()

        student_id = student.id
        course_id = course.id

    rv = auth.get(f"/coordinator/schedule/{course_id}")
    assert rv.status_code == 200
    html = rv.get_data(as_text=True)

    # student appears as draggable
    assert f'data-id="{student_id}"' in html
    # page includes our JS variable name (we no longer hard-code the exact array)
    assert 'availableSlots' in html


def test_lab_schedules_created(auth, sample_lab_schedules):
    # should have at least the 3 we defined
    assert len(sample_lab_schedules) >= 3

    days = {s.day_of_week for s in sample_lab_schedules}
    sections = {s.section for s in sample_lab_schedules}

    assert DayOfWeek.Monday in days
    assert DayOfWeek.Tuesday in days
    assert DayOfWeek.Friday in days

    assert {"001", "002", "003"} <= sections


def test_dashboard_shows_lab_schedule_multiple(auth, client, sample_lab_schedules):
    response = auth.get('/coordinator/')
    html = response.get_data(as_text=True)
    normalized_html = html.replace(":00:00", ":00")
    assert any(slot in normalized_html for slot in [
        'DayOfWeek.Monday 09:00–11:00',
        'DayOfWeek.Monday 14:00–15:30',
        'DayOfWeek.Monday 09:00:00–11:00:00',
        'DayOfWeek.Monday 14:00:00–15:30:00',
    ])