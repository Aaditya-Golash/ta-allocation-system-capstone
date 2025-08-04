import pytest
from datetime import date, timedelta
from sqlalchemy import func

from app.models import (
    TARequest, TAApplication, ApplicationStatus, Notification, Course
)
from app.extensions import db
from app.backend.deadlines import remind_application_deadlines

# ---------- FIXTURES ----------
@pytest.fixture
def instructor_user(app, db_session, sample_users):
    return sample_users['instructor']

@pytest.fixture
def student_user(app, db_session, sample_users):
    return sample_users['student']

@pytest.fixture
def fresh_course(app, db_session, instructor_user):
    # create a new course for testing
    course = Course(
        course_code='TEST100',
        title='Test Course',
        term='2025W1',
        section='A1',
        instructor_id=instructor_user.id,
        category='Test',
        is_active=True
    )
    db.session.add(course)
    db.session.commit()
    return course

@pytest.fixture
def deadline_request(app, db_session, fresh_course, instructor_user):
    # TARequest with deadline one day from today
    due = date.today() + timedelta(days=1)
    req = TARequest(
        instructor_id=instructor_user.id,
        course_id=fresh_course.id,
        status=None,
        is_active=True,
        application_deadline=due
    )
    db.session.add(req)
    db.session.commit()
    return req

# ---------- HELPERS ----------
def _count_notifications(user_id):
    return Notification.query.filter_by(user_id=user_id).count()

# ---------- TESTS ----------

def test_sends_one_reminder_per_pending_application(app, deadline_request, student_user, db_session):
    # create a pending application for the student
    app_row = TAApplication(
        student_id=student_user.id,
        course_id=deadline_request.course_id,
        status=ApplicationStatus.Pending
    )
    db.session.add(app_row)
    db.session.commit()

    before = _count_notifications(student_user.id)
    sent = remind_application_deadlines(days_before=1)
    assert sent == 1, "Expected one reminder to be sent"
    after = _count_notifications(student_user.id)
    assert after == before + 1

    # verify notification message mentions the course code and deadline
    notif = Notification.query.filter_by(user_id=student_user.id).order_by(Notification.id.desc()).first()
    assert f"Reminder: TA application for {deadline_request.course.course_code}" in notif.message
    assert str(deadline_request.application_deadline) in notif.message


def test_does_not_resend_if_already_sent(app, deadline_request, student_user, db_session):
    # seed an existing notification for this request
    prefix = f"Reminder: TA application for {deadline_request.course.course_code} "
    existing = Notification(
        user_id=student_user.id,
        message=prefix + "closes on " + str(deadline_request.application_deadline)
    )
    db.session.add(existing)
    db.session.commit()

    before = _count_notifications(student_user.id)
    sent = remind_application_deadlines(days_before=1)
    assert sent == 0, "Should not send duplicate reminders"
    after = _count_notifications(student_user.id)
    assert after == before
