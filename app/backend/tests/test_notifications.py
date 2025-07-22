import pytest
from datetime import date, timedelta, datetime
from flask import url_for
from sqlalchemy import func

from app.models import (
    User, Course, TARequest, TAApplication, ApplicationStatus,
    TAAssignment, AssignmentStatus, Notification, TARequestStatus
)
from app.extensions import db
from app.backend.deadlines import remind_application_deadlines  # adjust path if needed


# ---------- FIXTURES ----------

@pytest.fixture
def student_user(app, db_session):
    with app.app_context():
        return User.query.filter_by(email='student@gmail.com').first()


@pytest.fixture
def instructor_user(app, db_session):
    with app.app_context():
        return User.query.filter_by(email='instructor@gmail.com').first()


@pytest.fixture
def fresh_course_id(app, db_session, instructor_user):
    """Create a fresh course and return its ID (avoid detached objects)."""
    with app.app_context():
        c = Course(
            course_code='TEST101',
            title='Test Course',
            term='2025W2',
            section='999',
            instructor_id=instructor_user.id,
            category='Testing',
            is_active=True
        )
        db.session.add(c)
        db.session.commit()
        return c.id


@pytest.fixture
def ta_request_id(app, db_session, fresh_course_id, instructor_user):
    """Create a TARequest with a deadline 2 days from now and return its ID."""
    with app.app_context():
        req = TARequest(
            instructor_id=instructor_user.id,
            course_id=fresh_course_id,
            status=TARequestStatus.Pending,
            is_active=True,
            application_deadline=date.today() + timedelta(days=2)
        )
        db.session.add(req)
        db.session.commit()
        return req.id


# ---------- HELPERS ----------

def _count_notifications_for(user_id):
    return Notification.query.filter_by(user_id=user_id).count()


def _latest_notification_for(user_id):
    return (Notification.query
            .filter_by(user_id=user_id)
            .order_by(Notification.id.desc())
            .first())


# ---------- TESTS ----------

def test_apply_creates_notification(client, app, login_helper, student_user, fresh_course_id):
    resp = login_helper(student_user.email, 'password')
    assert resp.status_code in (200, 302)

    with app.app_context():
        before = _count_notifications_for(student_user.id)

    # Avoid url_for (needs server name); use direct path
    resp = client.post(f'/students/apply/{fresh_course_id}', follow_redirects=True)
    assert resp.status_code in (200, 302)

    with app.app_context():
        after = _count_notifications_for(student_user.id)
        assert after == before + 1
        notif = _latest_notification_for(student_user.id)
        assert "Application submitted" in notif.message


def test_withdraw_application_creates_notification(client, app, login_helper, student_user, fresh_course_id):
    resp = login_helper(student_user.email, 'password')
    assert resp.status_code in (200, 302)

    client.post(f'/students/apply/{fresh_course_id}', follow_redirects=True)

    with app.app_context():
        app_row = TAApplication.query.filter_by(
            student_id=student_user.id, course_id=fresh_course_id
        ).first()
        assert app_row is not None
        before = _count_notifications_for(student_user.id)

    resp = client.post(f'/students/withdraw/{app_row.id}', follow_redirects=True)
    assert resp.status_code in (200, 302)

    with app.app_context():
        after = _count_notifications_for(student_user.id)
        assert after == before + 1
        notif = _latest_notification_for(student_user.id)
        assert "withdrew your application" in notif.message


def test_accept_offer_creates_notification(client, app, login_helper, student_user, fresh_course_id):
    with app.app_context():
        assign = TAAssignment(
            student_id=student_user.id,
            course_id=fresh_course_id,
            scheduler_id=None,
            admin_id=None,
            staff_email="test@example.com",
            assignment_start_date=date.today(),
            assignment_end_date=date.today() + timedelta(days=30),
            lab_section="L1",
            is_active=True,
            auto_expire=False,
            expired_by_admin=False,
            status=AssignmentStatus.Pending
        )
        db.session.add(assign)
        db.session.commit()

    resp = login_helper(student_user.email, 'password')
    assert resp.status_code in (200, 302)

    with app.app_context():
        before = _count_notifications_for(student_user.id)

    resp = client.post(f'/students/accept_offer/{fresh_course_id}', follow_redirects=True)
    assert resp.status_code in (200, 302)

    with app.app_context():
        after = _count_notifications_for(student_user.id)
        assert after == before + 1
        notif = _latest_notification_for(student_user.id)
        assert "Offer accepted" in notif.message


def test_decline_offer_creates_notification(client, app, login_helper, student_user, fresh_course_id):
    with app.app_context():
        assign = TAAssignment(
            student_id=student_user.id,
            course_id=fresh_course_id,
            scheduler_id=None,
            admin_id=None,
            staff_email="test@example.com",
            assignment_start_date=date.today(),
            assignment_end_date=date.today() + timedelta(days=30),
            lab_section="L1",
            is_active=True,
            auto_expire=False,
            expired_by_admin=False,
            status=AssignmentStatus.Pending
        )
        db.session.add(assign)

        application = TAApplication(
            student_id=student_user.id,
            course_id=fresh_course_id,
            status=ApplicationStatus.Pending,
            application_date=datetime.now()
        )
        db.session.add(application)
        db.session.commit()

    resp = login_helper(student_user.email, 'password')
    assert resp.status_code in (200, 302)

    with app.app_context():
        before = _count_notifications_for(student_user.id)

    resp = client.post(f'/students/decline_offer/{fresh_course_id}', follow_redirects=True)
    assert resp.status_code in (200, 302)

    with app.app_context():
        after = _count_notifications_for(student_user.id)
        assert after == before + 1
        notif = _latest_notification_for(student_user.id)
        assert "declined the offer" in notif.message


def test_availability_update_creates_notification(client, app, login_helper, student_user):
    resp = login_helper(student_user.email, 'password')
    assert resp.status_code in (200, 302)

    with app.app_context():
        before = _count_notifications_for(student_user.id)

    payload = {'availability': ['Monday_09:00', 'Tuesday_10:00']}
    resp = client.post('/students/availability', data=payload, follow_redirects=True)
    assert resp.status_code in (200, 302)

    with app.app_context():
        after = _count_notifications_for(student_user.id)
        assert after == before + 1
        notif = _latest_notification_for(student_user.id)
        assert "availability has been updated" in notif.message.lower()


def test_deadline_job_creates_notifications(app, db_session, student_user, fresh_course_id, ta_request_id):
    """Ensure remind_application_deadlines sends exactly one notification when due."""
    with app.app_context():
        pending = TAApplication(
            student_id=student_user.id,
            course_id=fresh_course_id,
            status=ApplicationStatus.Pending,
            application_date=datetime.now()
        )
        db.session.add(pending)
        db.session.commit()

        # capture max id BEFORE job
        before_max_id = db.session.query(func.max(Notification.id)).scalar() or 0

        sent = remind_application_deadlines(days_before=2)
        assert sent == 1

        # new notifications for this user after job ran
        new_notifs = (Notification.query
                      .filter(Notification.user_id == student_user.id,
                              Notification.id > before_max_id)
                      .all())
        assert new_notifs, "No new notifications found for the student"

        # must contain the reminder
        assert any("Reminder" in n.message for n in new_notifs)

        course = Course.query.get(fresh_course_id)
        assert any(course.course_code in n.message for n in new_notifs)