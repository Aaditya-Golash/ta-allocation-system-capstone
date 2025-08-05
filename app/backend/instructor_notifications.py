# app/backend/instructor_notifications.py

from datetime import datetime, timedelta, date as _date
from zoneinfo import ZoneInfo

from flask import current_app, has_request_context
from sqlalchemy import event
from sqlalchemy.orm import Session as _Session, object_session

from app.extensions import db
from app.models import (
    User,
    Course,
    TARequest,
    TARequestStatus,
    TAReview,
)
from app.backend.notifications_service import notify_user

PACIFIC = ZoneInfo("America/Vancouver")


# ------------------ deferred after-commit queueing ------------------

def _ensure_after_commit_hook():
    if not hasattr(_Session, "_has_instructor_notif_hook"):
        @event.listens_for(_Session, "after_commit")
        def _after_commit(session):
            pending = getattr(session, "_pending_instructor_notifs", [])
            for func, args, kwargs in pending:
                try:
                    func(*args, **kwargs)
                except Exception:
                    pass
            session._pending_instructor_notifs = []
        _Session._has_instructor_notif_hook = True


def queue_notify(session: _Session, func, *args, **kwargs):
    _ensure_after_commit_hook()
    if not hasattr(session, "_pending_instructor_notifs"):
        session._pending_instructor_notifs = []
    session._pending_instructor_notifs.append((func, args, kwargs))


# ------------------ dates window logic ------------------

def _get_active_dates_row():
    """
    Return the active term row whose TA request window actually includes today.
    """
    today = datetime.now(PACIFIC).date()
    row = db.session.execute(
        """
        SELECT *
          FROM dates
         WHERE is_active = true
           AND :today BETWEEN ta_request_start AND ta_request_end
         ORDER BY id DESC
         LIMIT 1
        """,
        {"today": today}
    ).mappings().first()
    if not row:
        return None

    raw_start = row.get("ta_request_start")
    raw_end = row.get("ta_request_end")
    # Convert strings to date if necessary
    if isinstance(raw_start, str):
        raw_start = _date.fromisoformat(raw_start)
    if isinstance(raw_end, str):
        raw_end = _date.fromisoformat(raw_end)

    return {
        "ta_request_start": raw_start,
        "ta_request_end": raw_end,
    }


def _format_date(dt):
    return dt.strftime("%b %d, %Y")


def send_ta_request_window_notifications():
    today = datetime.now(PACIFIC).date()
    dates_row = _get_active_dates_row()
    if not dates_row:
        return

    ta_start = dates_row["ta_request_start"]
    ta_end = dates_row["ta_request_end"]
    upcoming = (ta_end - timedelta(days=2)) if ta_end else None

    # Ensure cache dict exists
    sent = current_app.config.get("INSTRUCTOR_TA_WINDOW_NOTIF_SENT")
    if sent is None:
        sent = {}
        current_app.config["INSTRUCTOR_TA_WINDOW_NOTIF_SENT"] = sent

    instructors = (
        User.query
        .join(Course, Course.instructor_id == User.id)
        .filter(Course.is_active == True)
        .all()
    )

    def notify_all(msg, url=None):
        for instr in instructors:
            notify_user(instr.id, msg, url)

    # Start notification
    if ta_start and today == ta_start:
        key = f"start_{ta_start.isoformat()}"
        if not sent.get(key):
            notify_all(
                f"TA request period has started (began {_format_date(ta_start)}). Please submit or update your TA request.",
                "/instructors"
            )
            sent[key] = True

    # Approaching end notification
    if upcoming and today == upcoming:
        key = f"approach_{ta_end.isoformat()}"
        if not sent.get(key):
            notify_all(
                f"TA request deadline is approaching on {_format_date(ta_end)} (2 days left). Submit or finalize your request if you haven't.",
                "/instructors"
            )
            sent[key] = True

    # End notification
    if ta_end and today == ta_end:
        key = f"ended_{ta_end.isoformat()}"
        if not sent.get(key):
            notify_all(
                f"TA request period has ended today ({_format_date(ta_end)}). No further updates accepted.",
                "/instructors"
            )
            sent[key] = True


# ------------------ model event hooks ------------------

def _after_tarequest_insert_update(mapper, connection, target: TARequest):
    # Only in real HTTP requests or in testing
    if not (has_request_context() or current_app.testing):
        return

    course = Course.query.get(target.course_id)
    code = course.course_code if course else f"(course {target.course_id})"
    instructor_id = target.instructor_id
    session = object_session(target) or db.session

    # Final allocation (filled + inactive)
    if target.status == TARequestStatus.Filled and not target.is_active:
        queue_notify(
            session, notify_user, instructor_id,
            f"Final allocation: your TA request for {code} has been marked completed/filled.",
            "/instructors"
        )
        return

    # Deactivation (non-filled)
    if not target.is_active and target.status != TARequestStatus.Filled:
        if hasattr(target, "_skip_deactivation_notif"):
            return
        queue_notify(
            session, notify_user, instructor_id,
            f"Your TA request for {code} was deactivated.",
            "/instructors"
        )
        return

    # Creation or update
    if target.status == TARequestStatus.Pending and target.is_active:
        queue_notify(
            session, notify_user, instructor_id,
            f"TA request for {code} submitted/updated.",
            "/instructors"
        )


def _after_tareview_insert(mapper, connection, target: TAReview):
    # Only in real HTTP requests or in testing
    if not (has_request_context() or current_app.testing):
        return

    # Skip hook if explicit flag set in view
    if getattr(target, "_skip_instructor_notif", False):
        return

    # Lookup full names and codes
    student = User.query.get(target.student_id)
    student_name = f"{student.firstname} {student.lastname}" if student else f"ID {target.student_id}"
    course = Course.query.get(target.course_id)
    course_code = course.course_code if course else f"ID {target.course_id}"

    instr_id = target.reviewer_id
    session = object_session(target) or db.session
    queue_notify(
        session, notify_user, instr_id,
        f"Review for {student_name} in course {course_code} submitted successfully.",
        "/instructors"
    )


def register_instructor_notification_handlers(app=None):
    event.listen(TARequest, "after_insert", _after_tarequest_insert_update)
    event.listen(TARequest, "after_update", _after_tarequest_insert_update)
    event.listen(TAReview, "after_insert", _after_tareview_insert)

    if app:
        sched = getattr(app, "scheduler", None) or app.extensions.get("scheduler")
        if sched:
            sched.add_job(
                func=send_ta_request_window_notifications,
                trigger="cron",
                hour=9,
                minute=0,
                id="instructor_ta_window_notifs",
                replace_existing=True,
                timezone="America/Vancouver"
            )