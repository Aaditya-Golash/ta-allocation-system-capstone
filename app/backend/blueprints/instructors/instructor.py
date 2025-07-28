from flask import Blueprint, render_template, request, redirect, url_for, abort, session, flash
from flask_security import auth_required, current_user
from app.extensions import db
from app.models import (
    User, Course, TARequest, TAReview, LabSchedule, TAAssignment,
    TARequestStatus, InstructorRequestResponse, ActionType
)
from sqlalchemy import func
from app.backend.blueprints.admin.admin import log_action,admin_bp
from datetime import datetime
import math


instructors_bp = Blueprint('instructors', __name__, url_prefix='/instructors')

@instructors_bp.before_request
def before_instructors_request():
    auth_required('session', 'token')

    if not current_user.has_role('instructor'):
        abort(403)
    else:
        session['current_role'] = 'instructor'


@instructors_bp.route('/', endpoint='dashboard')
def instructor_dashboard():
    instructor_id = current_user.id
    courses = Course.query.filter_by(instructor_id=instructor_id, is_active=True).all()

    course_info = []
    for course in courses:
        assignments = TAAssignment.query.filter_by(course_id=course.id).all()
        lab_count = LabSchedule.query.filter_by(course_id=course.id).count()
        assigned_tas = len(assignments)

        # Determine request status
        all_requests = TARequest.query.filter_by(
            course_id=course.id,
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
            User.query.get(a.student_id) or None
            for a in assignments
        ]

        # Grab newest request + response
        latest_req = (
            TARequest
            .query
            .filter_by(course_id=course.id)
            .order_by(TARequest.id.desc())
            .first()
        )
        requested_count = 0
        response_data = {}
        if latest_req:
            latest_resp = (
                InstructorRequestResponse
                .query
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
            "request_data": response_data
        })

    return render_template('instructor/instructor_dashboard.html', courses=course_info)


@instructors_bp.route('/requests/<int:course_id>', methods=['GET', 'POST'])
def instructor_requests(course_id):
    instructor_id = current_user.id
    ta_request = TARequest.query.filter_by(
        course_id=course_id,
        instructor_id=instructor_id
    ).first()
    
    course_code = request.args.get("course_code", default="")
    course_title = request.args.get("course_title", default="")

    if request.method == 'POST':
        # Parse course_id from either hidden field or selector
        course_id_str = request.form.get('course_id')
        course = Course.query.get(course_id)

        try:
            course_id = int(course_id_str)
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
        must_have_taken = bool(request.form.get('mustHaveTaken'))
        has_tad_before = bool(request.form.get('hasTAdBefore'))

        # === NEW: Validate & parse optional minRating ===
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
            existing = InstructorRequestResponse.query.filter_by(request_id=ta_request.id).first()
            if existing:
                existing.r_responses_details = response_data
            else:
                new_resp = InstructorRequestResponse(
                    request_id=ta_request.id,
                    r_question_id=1,
                    r_responses_details=response_data
                )
                db.session.add(new_resp)
            log_action(
                current_user.id,
                datetime.now(),
                ActionType.UPDATE_REQUEST,
                f"Instructor {current_user.id} updated TA request for {course.course_code}."
            )
        else:
            # Create new TARequest + response
            ta_request = TARequest(
                course_id=course_id,
                instructor_id=instructor_id,
                status=TARequestStatus.Pending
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
                datetime.now(),
                ActionType.REQUEST,
                f"Instructor {current_user.id} created TA request for {course_code}."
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
            InstructorRequestResponse
            .query
            .filter_by(request_id=ta_request.id)
            .order_by(InstructorRequestResponse.id.desc())
            .first()
        )
        if latest_resp and latest_resp.r_responses_details:
            existing_response_data = latest_resp.r_responses_details

    # Historical requests for display
    all_reqs = TARequest.query.filter_by(
        course_id=course_id,
        instructor_id=instructor_id
    ).all()
    for req in all_reqs:
        req.request_responses = (
            InstructorRequestResponse.query
            .filter_by(request_id=req.id)
            .order_by(InstructorRequestResponse.id.desc())
            .all()
        )

    courses = (
        Course.query
        .filter_by(instructor_id=instructor_id)
        .all()
    )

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
        overall = request.form.get('overall_rating')
        q_1 = request.form.get('q1')
        q_2 = request.form.get('q2')
        q_3 = request.form.get('q3')
        q_4 = request.form.get('q4')
        q_5 = request.form.get('q5')
        comment = request.form.get('comments')

        review_details = {
            "timeliness": q_1,
            "understanding": q_2,
            "communication": q_3,
            "recommendation": q_4,
            "interaction": q_5,
            "comments": comment
        }
        assignment = TAAssignment.query.filter_by(student_id=ta_id, course_id=course_id, is_active=True).first()
        review = TAReview(
            student_id=ta.id,
            course_id=course_id,
            ta_assignment_id=assignment.id,
            reviewer_id=current_user.id,
            action="Review Submitted",
            content=comment,
            rating=int(overall) if overall else None,
            review_details=review_details,
            is_active=True
        )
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
            db.session.add(review)
            db.session.commit()
            flash("Review submitted successfully!", "success")
        return redirect(url_for('instructors.ta_profile', ta_id=ta.id, course_id=course_id))

    return render_template('instructor/ta_reviews.html', ta=ta, course_id=course_id) 


@instructors_bp.route('/student/<string:name>')
def get_student_by_name(name):
    return render_template('instructor/instructor_dashboard.html', name=name)

@instructors_bp.route('/course/<string:course_name>')
def get_course_by_name(course_name):
    return render_template('instructor/instructor_dashboard.html', course_name=course_name)

@instructors_bp.route('/student/<string:name>/id/<int:id>')
def get_student_by_name_and_id(name, id):
    return render_template('instructor/instructor_dashboard.html', name=name, id=id)

@instructors_bp.route('/profile/<int:ta_id>/<int:course_id>')
@admin_bp.route('/profile/<int:ta_id>/<int:course_id>')
def ta_profile(ta_id, course_id):
    ta = User.query.get(ta_id)
    average_rating = db.session.query(func.avg(TAReview.rating)).filter(TAReview.student_id == ta_id).scalar()
    if average_rating is not None:
        average_rating = round(average_rating, 1)
    else:
        average_rating = "-"
    comments = db.session.query(TAReview.content).filter(TAReview.student_id == ta_id).all()
    comments = [c[0] for c in comments]
    if not ta:
        return "TA not found", 404

    average_rating = db.session.query(func.avg(TAReview.rating)) \
        .filter(TAReview.student_id == ta_id) \
        .scalar()
    average_rating = math.floor(average_rating) if average_rating is not None else None

    comments = [
        c[0] for c in db.session.query(TAReview.content)
                              .filter(TAReview.student_id == ta_id)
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
    req.is_active = False
    db.session.commit()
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
