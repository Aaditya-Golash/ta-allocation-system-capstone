from datetime import date, timedelta
from app.models import TARequest, TAApplication, ApplicationStatus
from app.backend.notifications_service import notify_user

def remind_application_deadlines(days_before: int = 2) -> int:
    """
    Send a reminder to students with PENDING applications when the TARequest
    deadline is `days_before` days away.
    """
    target = date.today() + timedelta(days=days_before)

    requests = (TARequest.query
                .filter(TARequest.is_active == True)
                .filter(TARequest.application_deadline == target)
                .all())

    total_sent = 0
    for req in requests:
        # All pending apps for this course
        pending_apps = (TAApplication.query
                        .filter_by(course_id=req.course_id, status=ApplicationStatus.Pending)
                        .all())

        notified = set()
        for app in pending_apps:
            if app.student_id in notified:
                continue
            msg = (f"Reminder: TA application for {req.course.course_code} "
                   f"closes on {req.application_deadline}.")
            notify_user(app.student_id, msg, "/students/dashboard")
            notified.add(app.student_id)
            total_sent += 1

    return total_sent