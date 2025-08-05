from datetime import datetime, timedelta, date
from datetime import datetime, timedelta, date
from zoneinfo import ZoneInfo
from sqlalchemy import and_
from app.models import TARequest, TAApplication, ApplicationStatus, Notification
from app.backend.notifications_service import notify_user

PACIFIC = ZoneInfo("America/Vancouver")


def remind_application_deadlines(days_before: int = 1) -> int:
    """
    Send a reminder to students with PENDING applications when the TARequest
    deadline is `days_before` days away. Only one reminder per course/student.
    """
    today_pst = datetime.now(PACIFIC).date()
    target = today_pst + timedelta(days=days_before)

    requests = (TARequest.query
                .filter(TARequest.is_active == True)
                .filter(TARequest.application_deadline == target)
                .all())

    total_sent = 0
    for req in requests:
        pending_apps = (TAApplication.query
                        .filter_by(course_id=req.course_id, status=ApplicationStatus.Pending)
                        .all())

        for app in pending_apps:
            # skip if we already sent this exact reminder for this course
            prefix = f"Reminder: TA application for {req.course.course_code} "
            already = (Notification.query
                       .filter(and_(
                           Notification.user_id == app.student_id,
                           Notification.message.like(prefix + "%")
                       ))
                       .first())
            if already:
                continue

            msg = (f"Reminder: TA application for {req.course.course_code} "
                   f"closes on {req.application_deadline}.")
            notify_user(app.student_id, msg, "/students/home")
            total_sent += 1

    return total_sent