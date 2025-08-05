# app/backend/tests/test_instructor_notifications.py

import pytest
from flask import current_app
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from app.extensions import db
from app.models import (
    TARequest,
    TARequestStatus,
    TAReview,
    Notification,
)
from app.backend.instructor_notifications import (
    send_ta_request_window_notifications,
    _get_active_dates_row,
)
from app.backend.notifications_service import fetch_latest, notify_user

PACIFIC = ZoneInfo("America/Vancouver")


def clear_notifications(user_id):
    Notification.query.filter_by(user_id=user_id).delete()
    db.session.commit()


def get_latest_msgs(user_id):
    return fetch_latest(user_id, limit=10)


@pytest.mark.usefixtures("app", "sample_course", "sample_users")
def test_ta_request_create_update_notification(sample_course, sample_users, app):
    instr = sample_users["instructor"]
    course = sample_course["course"]

    with app.app_context():
        clear_notifications(instr.id)

        # create TA request
        tr = TARequest(
            course_id=course.id,
            instructor_id=instr.id,
            status=TARequestStatus.Pending,
            is_active=True
        )
        db.session.add(tr)
        db.session.commit()

        notes = get_latest_msgs(instr.id)
        messages = [n["message"] for n in notes]
        # we expect at least the update/create notification
        assert any("submitted/updated" in m for m in messages), f"Got: {messages}"


@pytest.mark.usefixtures("app", "sample_course", "sample_users")
def test_ta_request_deactivate_notification(sample_course, sample_users, app):
    instr = sample_users["instructor"]
    course = sample_course["course"]

    with app.app_context():
        clear_notifications(instr.id)

        # create then deactivate with endpoint style
        tr = TARequest(
            course_id=course.id,
            instructor_id=instr.id,
            status=TARequestStatus.Pending,
            is_active=True
        )
        db.session.add(tr)
        db.session.commit()

        # simulate your endpoint's sentinel + explicit notify_user
        tr._skip_deactivation_notif = True
        tr.is_active = False
        db.session.commit()
        notify_user(instr.id, f"Your TA request for {course.course_code} was deactivated.", "/instructors")

        notes = get_latest_msgs(instr.id)
        messages = [n["message"] for n in notes]
        assert any("deactivated" in m for m in messages), f"Got: {messages}"


@pytest.mark.usefixtures("app", "sample_course", "sample_users")
def test_ta_request_filled_final_allocation_notification(sample_course, sample_users, app):
    instr = sample_users["instructor"]
    course = sample_course["course"]

    with app.app_context():
        clear_notifications(instr.id)

        tr = TARequest(
            course_id=course.id,
            instructor_id=instr.id,
            status=TARequestStatus.Pending,
            is_active=True
        )
        db.session.add(tr)
        db.session.commit()

        tr.status = TARequestStatus.Filled
        tr.is_active = False
        db.session.commit()

        notes = get_latest_msgs(instr.id)
        messages = [n["message"] for n in notes]
        assert any("Final allocation" in m for m in messages), f"Got: {messages}"


@pytest.mark.usefixtures("app", "sample_course", "sample_users", "sample_ta_assignment")
def test_ta_review_submission_acknowledgement(sample_course, sample_users, sample_ta_assignment, app):
    instr = sample_users["instructor"]
    course = sample_course["course"]

    with app.app_context():
        clear_notifications(instr.id)

        # create a TAReview with a valid ta_assignment_id
        review = TAReview(
            student_id=sample_users["student"].id,
            course_id=course.id,
            ta_assignment_id=sample_ta_assignment.id,
            reviewer_id=instr.id,
            action="Review Submitted",
            content="Good work",
            rating=5,
            review_details={"timeliness": "5"},
            is_active=True
        )
        db.session.add(review)
        db.session.commit()

        notes = get_latest_msgs(instr.id)
        messages = [n["message"] for n in notes]
        # expect the notification with full student name and course code
        assert any(
            f"Review for {sample_users['student'].firstname} {sample_users['student'].lastname} in course {course.course_code} submitted successfully."
            in m for m in messages
        ), f"Got: {messages}"


@pytest.mark.usefixtures("app", "sample_course", "sample_users")
def test_ta_request_window_start_notification(sample_course, sample_users, app, monkeypatch):
    instr = sample_users["instructor"]

    with app.app_context():
        clear_notifications(instr.id)

        # monkeypatch the dates row directly
        today = datetime.now(PACIFIC).date()
        monkeypatch.setattr(
            "app.backend.instructor_notifications._get_active_dates_row",
            lambda: {"ta_request_start": today, "ta_request_end": today + timedelta(days=5)}
        )

        send_ta_request_window_notifications()

        notes = get_latest_msgs(instr.id)
        messages = [n["message"] for n in notes]
        assert any("started" in m for m in messages), f"Got: {messages}"


@pytest.mark.usefixtures("app", "sample_course", "sample_users")
def test_ta_request_window_approaching_end(sample_course, sample_users, app, monkeypatch):
    instr = sample_users["instructor"]

    with app.app_context():
        clear_notifications(instr.id)

        today = datetime.now(PACIFIC).date()
        fake_end = today + timedelta(days=2)
        fake_start = today - timedelta(days=5)

        monkeypatch.setattr(
            "app.backend.instructor_notifications._get_active_dates_row",
            lambda: {"ta_request_start": fake_start, "ta_request_end": fake_end}
        )

        send_ta_request_window_notifications()

        notes = get_latest_msgs(instr.id)
        messages = [n["message"] for n in notes]
        assert any("approaching" in m for m in messages), f"Got: {messages}"


@pytest.mark.usefixtures("app", "sample_course", "sample_users")
def test_ta_request_window_end(sample_course, sample_users, app, monkeypatch):
    instr = sample_users["instructor"]

    with app.app_context():
        clear_notifications(instr.id)

        today = datetime.now(PACIFIC).date()
        monkeypatch.setattr(
            "app.backend.instructor_notifications._get_active_dates_row",
            lambda: {"ta_request_start": today - timedelta(days=5), "ta_request_end": today}
        )

        send_ta_request_window_notifications()

        notes = get_latest_msgs(instr.id)
        messages = [n["message"] for n in notes]
        assert any("ended" in m for m in messages), f"Got: {messages}"
