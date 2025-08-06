from flask import Blueprint, render_template, request, redirect, url_for, abort, session, flash
from flask_security import auth_required, current_user
from app.extensions import db
from app.models import (
    User, Course, TARequest, TAReview, LabSchedule, TAAssignment,
    TARequestStatus, InstructorRequestResponse, ActionType
)
from sqlalchemy import func
from app.backend.blueprints.admin.admin import log_action, admin_bp
from datetime import datetime
from app.backend.notifications_service import notify_user
import math

from app.backend.instructor_notifications import send_ta_request_window_notifications
from datetime import datetime
from zoneinfo import ZoneInfo

PACIFIC = ZoneInfo("America/Vancouver")

instructors_bp = Blueprint('instructors', __name__, url_prefix='/instructors')

@instructors_bp.before_request
def before_instructors_request():
    auth_required('session', 'token')
    if not current_user.has_role('instructor'):
        abort(403)
    session['current_role'] = 'instructor'

    send_ta_request_window_notifications()

@instructors_bp.route('/', endpoint='dashboard')
def instructor_dashboard():
    instructor_id = current_user.id
    courses = Course.query.filter_by(instructor_id=instructor_id, is_active=True).all()

    course_info = []
    for course in courses:
        assignments    = TAAssignment.query.filter_by(course_id=course.id, is_active=True).all()
        lab_count      = LabSchedule.query.filter_by(course_id=course.id).count()
        assigned_tas   = len(assignments)

        # Determine request status
        all_requests = TARequest.query.filter_by(
            course_id=course.id,
            instructor_id=instructor_id,
            is_active=True
        ).all()
        if not all_requests:
            status = "Not Requested"
        elif all(r.status == TARequestStatus.Filled for r in all_requests):
            status = "Filled"
        elif any(r.status == TARequestStatus.Pending for r in all_requests):
            status = "Pending"
        else:
            status = "In Progress"

        assigned_students = [
            User.query.get(a.student_id) for a in assignments
        ]

        # Grab newest request + response
        latest_req = (
            TARequest.query
                     .filter_by(course_id=course.id, instructor_id=instructor_id, is_active=True)
                     .order_by(TARequest.id.desc())
                     .first()
        )
        requested_count = 0
        response_data   = {}
        if latest_req:
            latest_resp = (
                InstructorRequestResponse.query
                                          .filter_by(request_id=latest_req.id)
                                          .order_by(InstructorRequestResponse.id.desc())
                                          .first()
            )
            if latest_resp and latest_resp.r_responses_details:
                response_data = latest_resp.r_responses_details
                try:
                    requested_count = int(response_data.get("num_tas", 0))
                except (TypeError, ValueError):
                    requested_count = 0

        course_info.append({
            "course": course,
            "lab_count": lab_count,
            "assigned_count": assigned_tas,
            "request_status": status,
            "assigned_students": assigned_students,
            "requested_count": requested_count,
            "request_data": response_data,
            "request_id": latest_req.id if latest_req else None
        })

    return render_template('instructor/instructor_dashboard.html', courses=course_info)

@instructors_bp.route('/requests/<int:course_id>', methods=['GET', 'POST'])
def instructor_requests(course_id):
    instructor_id = current_user.id
    ta_request = TARequest.query.filter_by(
        course_id=course_id,
        instructor_id=instructor_id,
        is_active=True
    ).first()

    course_code  = request.args.get("course_code", "")
    course_title = request.args.get("course_title", "")

    if request.method == 'POST':
        # Parse course_id from either hidden field or selector
        cid = request.form.get('course_id')
        try:
            course_id = int(cid)
        except (TypeError, ValueError):
            try:
                course_id = int(request.form.get('selected_course_id', 0))
            except (TypeError, ValueError):
                course_id = 0

        # Fetch Course for logging & feedback
        course = Course.query.get(course_id)

        # Read standard fields
        num_tas        = request.form.get('numTAs')
        min_gpa        = request.form.get('minGPA')
        min_grade      = request.form.get('minGrade')
        how_recent     = request.form.get('howRecent')
        academic_level = request.form.get('academicLevel')
        has_tad_before = bool(request.form.get('hasTAdBefore'))

        # Validate & parse optional minRating
        min_rating_raw = request.form.get('minRating')
        validated_rating = None
        if min_rating_raw:
            try:
                val = float(min_rating_raw)
                if val < 1 or val > 5:
                    raise ValueError
                validated_rating = val
            except ValueError:
                flash("Minimum TA rating must be between 1 and 5.", "danger")
                return redirect(request.url)
        # If blank, validated_rating stays None

        # === NEW: Capture requested skills text ===
        requested_skills = request.form.get('requestedSkills', '').strip()

        # Read roles checkboxes
        roles = request.form.getlist('roles')

        # Build response_data dict with our new fields
        response_data = {
            "num_tas": num_tas,
            "min_gpa": min_gpa,
            "min_grade": min_grade,
            "how_recent": how_recent,
            "academic_level": academic_level,
            "has_tad_before": has_tad_before,
            "min_rating": validated_rating,        # UPDATED: use validated float or None
            "preferred_roles": roles,
            "requested_skills": requested_skills   # ADDED: new field
        }

        if ta_request:
            # Update existing TARequest + response
            ta_request.status = TARequestStatus.Pending
            existing_resp = InstructorRequestResponse.query.filter_by(request_id=ta_request.id).first()
            if existing_resp:
                existing_resp.r_responses_details = response_data
            else:
                new_resp = InstructorRequestResponse(
                    request_id=ta_request.id,
                    r_question_id=1,
                    r_responses_details=response_data
                )
                db.session.add(new_resp)

            log_action(
                current_user.id,
                datetime.now(PACIFIC),
                ActionType.UPDATE_REQUEST,
                f"Instructor {current_user.id} updated TA request for {course.course_code} - {course.title}."
            )
        else:
            # Create new TARequest + response
            ta_request = TARequest(
                course_id=course_id,
                instructor_id=instructor_id,
                status=TARequestStatus.Pending,
                is_active=True
            )
            db.session.add(ta_request)
            db.session.flush()

            new_resp = InstructorRequestResponse(
                request_id=ta_request.id,
                r_question_id=1,
                r_responses_details=response_data
            )
            db.session.add(new_resp)

            log_action(
                current_user.id,
                datetime.now(PACIFIC),
                ActionType.REQUEST,
                f"Instructor {current_user.id} created TA request for {course.course_code} - {course.title}."
            )

        db.session.commit()

        # Flash success
        if course:
            flash(f"Request for {course.course_code} submitted!", "success")
        else:
            flash("TA request submitted/updated.", "success")
        return redirect(url_for('instructors.dashboard'))

    # GET: pre-fill existing response data
    existing_response_data = {}
    if ta_request:
        latest_resp = (
            InstructorRequestResponse.query
                                      .filter_by(request_id=ta_request.id)
                                      .order_by(InstructorRequestResponse.id.desc())
                                      .first()
        )
        if latest_resp and latest_resp.r_responses_details:
            existing_response_data = latest_resp.r_responses_details

    # Historical requests for display
    all_reqs = TARequest.query.filter_by(
        course_id=course_id,
        instructor_id=instructor_id,
        is_active=True
    ).all()
    for req in all_reqs:
        req.request_responses = (
            InstructorRequestResponse.query
                                      .filter_by(request_id=req.id)
                                      .order_by(InstructorRequestResponse.id.desc())
                                      .all()
        )

    courses = Course.query.filter_by(instructor_id=instructor_id, is_active=True).all()

    return render_template(
        'instructor/instructor_requests.html',
        course_id=course_id,
        course_code=course_code,
        course_title=course_title,
        courses=courses,
        existing=existing_response_data,
        requests=all_reqs
    )

@instructors_bp.route('/reviews/<int:ta_id>/<int:course_id>', methods=['GET', 'POST'])
def ta_reviews(ta_id, course_id):
    ta = User.query.get(ta_id)
    if not ta:
        return "TA not found", 404
    if request.method == 'POST':
        overall  = request.form.get('overall_rating')
        q_1      = request.form.get('q1')
        q_2      = request.form.get('q2')
        q_3      = request.form.get('q3')
        q_4      = request.form.get('q4')
        q_5      = request.form.get('q5')
        comment  = request.form.get('comments')

        review_details = {
            "timeliness":     q_1,
            "understanding":  q_2,
            "communication":  q_3,
            "recommendation": q_4,
            "interaction":    q_5,
            "comments":       comment
        }
        assignment = TAAssignment.query.filter_by(
            student_id=ta.id,
            course_id=course_id,
            is_active=True
        ).first()
        if assignment:
            review = TAReview(
                student_id       = ta.id,
                course_id        = course_id,
                ta_assignment_id = assignment.id,
                reviewer_id      = current_user.id,
                action           = "Review Submitted",
                content          = comment,
                rating           = int(overall) if overall else None,
                review_details   = review_details,
                is_active        = True
            )
            # tell the hook to skip sending
            review._skip_instructor_notif = True
            db.session.add(review)
            db.session.commit()

            # explicit notification with full name & code
            student_name = f"{ta.firstname} {ta.lastname}"
            course_obj = Course.query.get(course_id)
            course_code = course_obj.course_code if course_obj else f"ID {course_id}"
            notify_user(
                current_user.id,
                f"Review for {student_name} in course {course_code} submitted successfully.",
                "/instructors"
            )

            flash("Review submitted successfully!", "success")
        return redirect(url_for('instructors.ta_profile', ta_id=ta.id, course_id=course_id))

    return render_template('instructor/ta_reviews.html', ta=ta, course_id=course_id)

@instructors_bp.route('/profile/<int:ta_id>/<int:course_id>')
@admin_bp.route('/profile/<int:ta_id>/<int:course_id>')
def ta_profile(ta_id, course_id):
    ta = User.query.get(ta_id)
    if not ta:
        return "TA not found", 404

    average_rating = db.session.query(func.avg(TAReview.rating)) \
        .filter(TAReview.student_id == ta_id) \
        .scalar()
    average_rating = math.floor(average_rating) if average_rating is not None else None

    comments = [
        c[0] for c in db.session.query(TAReview.content)
                              .filter(TAReview.student_id == ta_id) \
        .all()
    ]

    return render_template(
        'instructor/ta_profile.html',
        ta=ta,
        course_id=course_id,
        average_rating=average_rating,
        comments=comments
    )

@instructors_bp.route('/requests/<int:req_id>/deactivate', methods=['POST'])
def deactivate_request(req_id):
    """Soft-delete a TARequest so it no longer shows up."""
    req = TARequest.query.get_or_404(req_id)
    if req.instructor_id != current_user.id:
        abort(403)
    req._skip_deactivation_notif = True
    req.is_active = False
    db.session.commit()

    # explicit deactivation notification
    course = None
    try:
        course = Course.query.get(req.course_id)
        course_code = course.course_code if course else f"(course {req.course_id})"
    except Exception:
        course_code = f"(course {req.course_id})"
    notify_user(current_user.id, f"Your TA request for {course_code} was deactivated.", "/instructors")

    flash('Request deactivated.', 'info')
    return redirect(url_for('instructors.dashboard'))

@instructors_bp.route('/requests/<int:req_id>/complete', methods=['POST'])
def complete_request(req_id):
    req = TARequest.query.get_or_404(req_id)
    if req.instructor_id != current_user.id:
        abort(403)
    # mark filled and hide from dashboard
    req.status    = TARequestStatus.Filled
    req.is_active = False
    db.session.commit()
    flash('Request marked as completed.', 'success')
    return redirect(url_for('instructors.dashboard'))