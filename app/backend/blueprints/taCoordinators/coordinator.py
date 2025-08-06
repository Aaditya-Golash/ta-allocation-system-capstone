import base64
import re
from sqlalchemy.sql import exists
from glob import escape
from operator import and_, not_
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, abort, jsonify, current_app
from app.extensions import db
from app.models import AssignmentStatus, DayOfWeek, StudentDepartmentPreference, StudentSchedule, Term,InstructorRequestQuestion, InstructorRequestResponse, User, Course, TARequest, TAApplication, ApplicationStatus, LabSchedule, CourseSchedule, TAAssignment, Role, UserRole, Date, ActionType
from flask_login import current_user
from flask_security import auth_required
from sqlalchemy.orm import joinedload
from datetime import date, datetime, time
from app.backend.blueprints.admin.services import set_term_date, manage_term_dates
from app.backend.blueprints.admin.admin import admin_bp
from app.backend.blueprints.taCoordinators.services import allowed_file, cleanup_temp_file, import_courses_from_csv
# from markupsafe import escape
import re
from sqlalchemy import func, case
from flask import request as flask_request 

from werkzeug.utils import secure_filename
import os
import pandas as pd # type: ignore
import uuid
from app.backend.blueprints.admin.admin import log_action
from datetime import datetime
from zoneinfo import ZoneInfo

PACIFIC = ZoneInfo("America/Vancouver")

# Map DayOfWeek enum members directly to 0–4
DAY_TO_INDEX = {
    DayOfWeek.Monday:    0,
    DayOfWeek.Tuesday:   1,
    DayOfWeek.Wednesday: 2,
    DayOfWeek.Thursday:  3,
    DayOfWeek.Friday:    4
}

ta_coordinators_bp = Blueprint('ta_coordinator', __name__, url_prefix='/coordinator')

@ta_coordinators_bp.before_request
def before_ta_coordinators_request():
    auth_required('session', 'token')

    if not current_user.has_role('scheduler'):
        abort(403)
    else:
        session['current_role'] = 'scheduler'

# Coordinator Dashboard showing course requests and applications summary
@ta_coordinators_bp.route('/')
def dashboard():
    session['current_role'] = 'scheduler'
    query = request.args.get('query', '').lower().strip()
    status_filter = request.args.get('status', 'all').lower()

    courses = (
        db.session.query(
            Course,
            User,
            TARequest,
            func.sum(
                case(
                    ((TAAssignment.is_active == True) & (TAAssignment.status == 'Accepted'),1),
                    else_=0
                )
            ).label('assigned_tas_count')
        )
        .join(User, Course.instructor_id == User.id)
        .outerjoin(TARequest, TARequest.course_id == Course.id)
        .outerjoin(TAAssignment, TAAssignment.course_id == Course.id)
        .group_by(Course.id, User.id, TARequest.id)
        .all()
    )

    if query:
        courses = [
            c for c in courses
            if query in c.Course.course_code.lower()
            or query in c.Course.title.lower()
            or query in f"{c.User.firstname} {c.User.lastname}".lower()
        ]

    fulfilled_map = {}
    for course in courses:
        course_id = course.Course.id
        lab_slots = LabSchedule.query.filter_by(course_id=course_id).count()
        accepted_assignments = (
            TAAssignment.query
            .filter_by(course_id=course_id, status=AssignmentStatus.Accepted, is_active=True)
            .count()
        )
        has_pending_offers = (
            TAAssignment.query
            .filter_by(course_id=course_id, status=AssignmentStatus.Pending, is_active=True)
            .first() is not None
        )

        if not course.Course.is_active:
            status = "Inactive"
        elif accepted_assignments >= lab_slots and lab_slots > 0:
            status = "Fulfilled"
        elif has_pending_offers:
            status = "Pending"
        else:
            status = "Active"

        fulfilled_map[course_id] = {
            'status': status,
            'filled': accepted_assignments,
            'total': lab_slots
        }

    if status_filter != "all":
        courses = [
            c for c in courses
            if fulfilled_map.get(c.Course.id, {}).get('status', '').lower() == status_filter
        ]

    app_query = request.args.get('app_query', '').lower().strip()
    app_status_filter = request.args.get('app_status', 'all').lower()

    applications = (
        db.session.query(TAApplication, User, Course, TAAssignment)
        .join(User, TAApplication.student_id == User.id)
        .join(Course, TAApplication.course_id == Course.id)
        .outerjoin(TAAssignment, (TAAssignment.course_id == Course.id) & (TAAssignment.student_id == User.id))
        .filter(TAApplication.status != ApplicationStatus.Withdrawn)
        .all()
    )

    if app_query:
        applications = [
            a for a in applications
            if app_query in f"{a[1].firstname} {a[1].lastname}".lower()
            or app_query in a[2].course_code.lower()
        ]

    if app_status_filter != "all":
        applications = [
            a for a in applications
            if (a[3] and a[3].status and a[3].status.value.lower() == app_status_filter)
            or (not a[3] and app_status_filter == "unassigned")
        ]

    no_applications_count = (
        db.session.query(Course)
        .outerjoin(TAApplication, TAApplication.course_id == Course.id)
        .filter(TAApplication.id.is_(None))
        .count()
    )

    declined_applications_count = (
        db.session.query(TAAssignment)
        .filter(TAAssignment.status == 'Declined')
        .filter(TAAssignment.is_active == True)
        .count()
    )

    availability = {}
    for slot in LabSchedule.query.all():
        availability.setdefault(slot.course_id, []).append({
            'day': slot.day_of_week,
            'start': slot.start_time.strftime('%H:%M'),
            'end': slot.end_time.strftime('%H:%M')
        })

    page_courses = int(request.args.get('page_courses', 1))
    per_page_courses = int(request.args.get('per_page_courses', 8))
    page_students = int(request.args.get('page_students', 1))
    per_page_students = int(request.args.get('per_page_students', 8))

    courses_paginated, total_courses = paginate(courses, page_courses, per_page_courses)
    applications_paginated, total_students = paginate(applications, page_students, per_page_students)


    return render_template(
        'coordinator/ta_coordinator_dashboard.html',
        courses=courses_paginated,
        applications=applications_paginated,
        no_applications_count=no_applications_count,
        declined_applications_count=declined_applications_count,
        availability=availability,
        fulfilled_map=fulfilled_map,
        page_courses=page_courses,
        total_courses=total_courses,
        per_page_courses=per_page_courses,
        page_students=page_students,
        total_students=total_students,
        per_page_students=per_page_students
    )

# ==============Dates==============

@ta_coordinators_bp.route("/dates", methods=["GET", "POST"])
def set_dates():
    terms = db.session.query(Date).all()
    has_admin_role = False
    current_user_roles = UserRole.query.filter_by(user_id=current_user.id).all()
    role_ids = [ur.role_id for ur in current_user_roles]
    if 4 in role_ids:
        has_admin_role = True

    return render_template(
        "/setting_dates.html",
        current_year=datetime.now().year,
        terms=terms,
        has_admin_role=has_admin_role
    )

@ta_coordinators_bp.route("/term-dates", methods=["POST"])
def coordinator_term_dates():
    role_ids = [ur.role_id for ur in UserRole.query.filter_by(user_id=current_user.id).all()]
    if not any(r in [4, 3] for r in role_ids):
        abort(403)
    success, message = set_term_date(request.form)
    flash(message, "success" if success else "danger")
    return redirect(request.referrer or url_for('ta_coordinator.set_dates'))


@ta_coordinators_bp.route("/manage-term", methods=["POST"])
def coordinator_manage_term():
    role_ids = [ur.role_id for ur in UserRole.query.filter_by(user_id=current_user.id).all()]
    if not any(r in [4, 3] for r in role_ids):
        abort(403)
    term_id = request.form.get("term_id")
    term = manage_term_dates(term_id)
    status = 'activated' if term.is_active else 'deactivated'    
    flash(f"Term: {term.name} {status} successfully.", "success")
    return redirect(request.referrer or url_for('ta_coordinator.set_dates'))


# ==============CSV Uploads============== #
@ta_coordinators_bp.route("/upload", methods=["GET", "POST"])
def coordinator_upload():
    active_terms = Term.query.order_by(Term.code).all()
    return render_template("coordinator/upload.html", terms = active_terms)

@ta_coordinators_bp.route('/upload_courses', methods=["POST"])
def upload_courses():

    if 'file' not in request.files:
        flash('No file found in request.', 'error')
        return redirect(url_for('ta_coordinator.coordinator_upload'))
    
    file = request.files['file']

    if file.filename == '':
        flash('No file selected for uploading.', 'error')
        return redirect(url_for('ta_coordinator.coordinator_upload'))
    
    term_id = request.form.get('term_id')
    if not term_id:
        flash('You must select a term.', 'error')
        return redirect(url_for('ta_coordinator.coordinator_upload'))
    
    # this is a successful file upload: file was found in form and of the correct type
    if file and allowed_file(file.filename):
        
        cleanup_temp_file(session.get('temp_filename'))

        original_filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4().hex}_{original_filename}"
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(filepath)

        session['temp_filename'] = unique_filename
        session['term_id'] = term_id

        return redirect(url_for('ta_coordinator.preview_upload'))
        
    flash('File type not allowed.', 'error')
    return redirect(url_for('ta_coordinator.coordinator_upload'))


@ta_coordinators_bp.route('/preview_upload')
def preview_upload():
    temp_filename = session.get('temp_filename')
    if not temp_filename:
        flash('No file is currently being processed. Please upload a new one.', 'info')
        return redirect(url_for('ta_coordinator.coordinator_upload'))
    
    filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], temp_filename)
    if not os.path.exists(filepath):
        flash('The temporary file was not found. Please upload again.', 'error')
        session.pop('temp_filename', None)
        return redirect(url_for('ta_coordinator.coordinator_upload'))
    
    term_id = session.get('term_id')
    selected_term = Term.query.get(term_id)
    
    if not selected_term:
        flash("selected term not found.", "error")
        return redirect(url_for('ta_coordinator.coordinator_upload'))
    
    try:
        data = pd.read_csv(filepath)
        data.fillna('', inplace=True)

        required_columns = [
            'Discipline', 'Course Code', 'Section Code', 'Course Title'
        ]

        if not all(col in data.columns for col in required_columns):
            flash(f"CSV is missing one or more required columns: {', '.join(required_columns)}", 'error')
            cleanup_temp_file(temp_filename)
            session.pop('temp_filename', None)
            return redirect(url_for('ta_coordinator.coordinator_upload'))
            
        headers = data.columns.tolist()
        preview_data = data.head(50).to_dict(orient='records')
        return render_template('coordinator/upload_preview.html', headers = headers, data = preview_data, selected_term = selected_term.code)

    except Exception as e:
        flash(f'An error occurred during file read: {e}', 'error')
        cleanup_temp_file(temp_filename)
        session.pop('temp_filename', None)
        return redirect(url_for('ta_coordinator.coordinator_upload'))
    


@ta_coordinators_bp.route('/commit_file', methods=["POST"])
def commit_file():
    temp_filename = session.get('temp_filename')
    if not temp_filename:
        flash('Your session has expired. Please upload the file again.', 'error')
        return redirect(url_for('ta_coordinator.coordinator_upload'))
    
    filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], temp_filename)
    term_code = session.get('term_id')

    try:
        import_courses_from_csv(filepath, term_code)
        flash('CSV data successfully processed!', 'success')
    except ValueError as e:
        flash(str(e), 'error')
    finally:
        cleanup_temp_file(temp_filename)
        session.pop('temp_filename', None)
    
    return redirect(url_for('ta_coordinator.dashboard'))


# View assignment details for a specific course, including instructor request and candidates
@ta_coordinators_bp.route('/assignments/<int:course_id>')
@admin_bp.route('/assignments/<int:course_id>')
def view_assignment(course_id):
    course = Course.query.get_or_404(course_id)
    instructor = User.query.get_or_404(course.instructor_id)

    request_record = TARequest.query.filter_by(course_id=course_id).first()
    request_data = {}

    if request_record:
        responses = (
            db.session.query(InstructorRequestResponse, InstructorRequestQuestion)
            .join(InstructorRequestQuestion, InstructorRequestResponse.r_question_id == InstructorRequestQuestion.id)
            .filter(InstructorRequestResponse.request_id == request_record.id)
            .all()
        )

        question_map = {
            "Number of Teaching Assistant Requested": "num_requested_tas",
            "Minimum Grade Point Average": "minimum_grade",
            "Required Academic Level": "academic_level",
            "Is previous TA Experience Preferred?": "ta_experience_preferred",
            "Specific students you would like to request:": "preferred_students",
            "How recently should the TA have taken this course?": "course_taken_within",
            "Minimum TA Rating": "minimum_ta_rating",
            "Does the student need to have taken the course before": "prior_course_taken"
        }

        for response, question in responses:
            answer = response.r_responses_details.get("answer", "")
            mapped_key = question_map.get(question.question_text)
            if mapped_key:
                request_data[mapped_key] = answer

    courses = Course.query.all()
    sections = db.session.query(Course.section).filter_by(course_code=course.course_code).all()
    sections = [s[0] for s in sections]

    lab_sections = LabSchedule.query.filter_by(course_id=course_id).all()

    applications = (
        db.session.query(TAApplication, User)
        .join(User, TAApplication.student_id == User.id)
        .filter(TAApplication.course_id == course_id)
        .all()
    )

    candidates = []
    for app, student in applications:
        candidates.append({
            'student': student,
            'gpa': "90%", 
            'ta_experience': True if student.student_profile and student.student_profile.ta_experience else False
        })

    return render_template(
        'coordinator/assignment_details.html',
        course=course,
        instructor=instructor,
        request_data=request_data,
        courses=courses,
        sections=sections,
        candidates=candidates,
        lab_sections=lab_sections,
        selected_course_id=course.id,
        selected_section=course.section
    )

# View full instructor request details (only delete functions currently)
@ta_coordinators_bp.route('/assignments/<int:course_id>/assign/<lab_section>', methods=['POST'])
def assign_ta(course_id, lab_section):
    student_id = request.form.get('student_id')
       # ——— #411: detect and block time-overlap ———
    if student_id:
        # look up this slot’s schedule
        slot = LabSchedule.query.filter_by(
            course_id=course_id, lab_section=lab_section
        ).first()
        if slot:
            conflict = (
                TAAssignment.query
                  .join(LabSchedule, LabSchedule.course_id == TAAssignment.course_id)
                  .filter(TAAssignment.student_id == int(student_id))
                  .filter(LabSchedule.day_of_week == slot.day_of_week)
                  .filter(LabSchedule.start_time < slot.end_time)
                  .filter(LabSchedule.end_time   > slot.start_time)
                  .first()
            )
            if conflict:
                flash(
                  f"⚠️ Overlap: already assigned to "
                  f"{conflict.course.title} ({conflict.lab_section}) on "
                  f"{conflict.lab_schedule.day_of_week.name} "
                  f"{conflict.lab_schedule.start_time.strftime('%H:%M')}-"
                  f"{conflict.lab_schedule.end_time.strftime('%H:%M')}",
                  'warning'
                )
                return redirect(
                  url_for('ta_coordinator.view_assignment', course_id=course_id)
                )
    assignment = TAAssignment.query.filter_by(course_id=course_id, lab_section=lab_section).first()

    if student_id:
        if assignment:
            assignment.student_id = student_id
        else:
            assignment = TAAssignment(
                course_id=course_id,
                lab_section=lab_section,
                student_id=student_id,
                scheduler_id=current_user.id,
                staff_email=current_user.email,
                assignment_start_date=date.today(),
                assignment_end_date=date(2025, 12, 31),
                is_active=True,
                auto_expire=False,
                expired_by_admin=False,
                status='Pending'
            )
            db.session.add(assignment)
    else:
        if assignment:
            db.session.delete(assignment)

    db.session.commit()
    return redirect(url_for('ta_coordinator.view_assignment', course_id=course_id))

# View full student TA application details
@ta_coordinators_bp.route('/request/<int:course_id>')
@admin_bp.route('/request/<int:course_id>')
def request_details(course_id):
    course = Course.query.get_or_404(course_id)
    instructor = User.query.get(course.instructor_id)

    request_data = {}
    request_record = TARequest.query.filter_by(course_id=course_id).first()

    if request_record:
        response = InstructorRequestResponse.query.filter_by(request_id=request_record.id).first()

        if response:
            response_dict = response.r_responses_details or {}

            request_data = {
                "num_tas": response_dict.get("num_tas"),
                "must_have_taken": response_dict.get("must_have_taken"),
                "min_grade": response_dict.get("min_grade"),
                "how_recent": response_dict.get("how_recent"),
                "academic_level": response_dict.get("academic_level"),
                "has_tad_before": response_dict.get("has_tad_before"),
                "preferred_roles": response_dict.get("preferred_roles"),
                "preferred_students": response_dict.get("preferred_students"),
                "min_rating": response_dict.get("min_rating")
            }

    user_role=UserRole.query.filter_by(user_id=current_user.id).first()
    role=Role.query.filter_by(id=user_role.role_id).first()
    role_name = role.name if role else None

    return render_template(
        'coordinator/request_details.html',
        course=course,
        instructor=instructor,
        request=request_data,
        user_role=role_name,
        has_request=bool(request_record)
    )

# Editting a request from coordinator pov
@ta_coordinators_bp.route('/request/<int:course_id>/edit', methods=['GET', 'POST'])
def edit_request(course_id):
    course = Course.query.get_or_404(course_id)

    request_record = TARequest.query.filter_by(course_id=course_id).first()
    if not request_record:
        request_record = TARequest(course_id=course_id, is_active=True)
        db.session.add(request_record)
        db.session.commit()

    response = InstructorRequestResponse.query.filter_by(request_id=request_record.id).first()

    if request.method == 'POST':
        updated_data = {
            "num_tas": request.form.get("num_tas"),
            "min_gpa": request.form.get("min_gpa"),
            "min_grade": request.form.get("min_grade"),
            "how_recent": request.form.get("how_recent"),
            "academic_level": request.form.get("academic_level"),
            "must_have_taken": bool(request.form.get("must_have_taken")),
            "has_tad_before": bool(request.form.get("has_tad_before")),
            "min_rating": request.form.get("min_rating"),
            "preferred_roles": request.form.getlist("preferred_roles")
        }
        if response:
            response.r_responses_details = updated_data
        else:
            question_id = InstructorRequestQuestion.query.first().id if InstructorRequestQuestion.query.first() else 1
            response = InstructorRequestResponse(
                request_id=request_record.id,
                r_question_id=question_id,
                r_responses_details=updated_data
            )
            db.session.add(response)
        db.session.commit()
        return redirect(url_for('ta_coordinator.request_details', course_id=course_id))

    request_data = response.r_responses_details if response else {}
    return render_template("coordinator/edit_request.html", course=course, data=request_data)

# Delete a student TA application
@ta_coordinators_bp.route('/applications/<int:application_id>')
@admin_bp.route('/applications/<int:application_id>')
def view_application(application_id):
    result = (
        db.session.query(TAApplication, User, Course)
        .join(User, TAApplication.student_id == User.id)
        .join(Course, TAApplication.course_id == Course.id)
        .filter(TAApplication.id == application_id)
        .first()
    )

    if not result:
        return "Application not found", 404

    application, applicant, course = result

    student_applications = (
        db.session.query(TAApplication, Course)
        .join(Course, TAApplication.course_id == Course.id)
        .filter(TAApplication.student_id == applicant.id)
        .all()
    )

    return render_template(
        'coordinator/application_details.html',
        application=application,
        applicant=applicant,
        course=course,
        student_applications=student_applications,
        ApplicationStatus=ApplicationStatus 
    )

# Delete full TA request and associated records for a course
@ta_coordinators_bp.route('/applications/<int:application_id>/delete', methods=['POST'])
def delete_application(application_id):
    application = TAApplication.query.get_or_404(application_id)
    db.session.delete(application)
    db.session.commit()
    return redirect(url_for('ta_coordinator.dashboard'))

# Delete full TA request and associated records for a course
@ta_coordinators_bp.route('/request/course/<int:course_id>/delete', methods=['POST'])
def delete_full_request(course_id):
    applications = TAApplication.query.filter_by(course_id=course_id).all()
    for app in applications:
        db.session.delete(app)

    assignments = TAAssignment.query.filter_by(course_id=course_id).all()
    for assignment in assignments:
        db.session.delete(assignment)

    ta_request = TARequest.query.filter_by(course_id=course_id).first()
    if ta_request:
        responses = InstructorRequestResponse.query.filter_by(request_id=ta_request.id).all()
        for response in responses:
            db.session.delete(response)
        db.session.delete(ta_request)

    course_record = Course.query.get_or_404(course_id)
    db.session.delete(course_record)

    db.session.commit()
    return redirect(url_for('ta_coordinator.dashboard'))

# Submit new assignment filters (placeholder endpoint for now)
@ta_coordinators_bp.route('/assignments/<int:course_id>/apply_request', methods=['POST'])
def apply_request(course_id):
    return redirect(url_for('ta_coordinator.view_assignment', course_id=course_id))

# Issue board view for coordinators
@ta_coordinators_bp.route('/issue_board')
def issue_board():
    no_applicants = (
        db.session.query(Course)
        .outerjoin(TAApplication, TAApplication.course_id == Course.id)
        .filter(TAApplication.id.is_(None))
        .filter(Course.is_active == True)
        .all()
    )

    declined_assignments = (
        db.session.query(TAAssignment)
        .join(Course, TAAssignment.course_id == Course.id)
        .filter(TAAssignment.status == 'Declined')
        .filter(TAAssignment.is_active == True)
        .filter(Course.is_active == True)
        .all()
    )


    return render_template(
        'coordinator/issue_board.html',
        no_applicants=no_applicants,
        declined_assignments=declined_assignments
    )


@ta_coordinators_bp.route('/select', methods=['GET', 'POST'])
def select_course():
    courses = Course.query.order_by(Course.course_code).all()
    if request.method == 'POST':
        course_id = request.form.get('course_id')
        if not course_id:
            flash("Please select a course to schedule.", "danger")
            return redirect(url_for('ta_coordinator.select_course'))
        return redirect(url_for('ta_coordinator.schedule', course_id=course_id))
    return render_template('coordinator/select_course.html', courses=courses)

def display_year(year):
    if year == 6:
        return "Master's"
    elif year == 7:
        return "PhD"
    suffix = {1: "st", 2: "nd", 3: "rd"}.get(year if year < 20 else year % 10, "th")
    return f"{year}{suffix}"


@ta_coordinators_bp.route('/schedule/<int:course_id>')
def schedule(course_id):
    course = Course.query.get_or_404(course_id)

    # develop: filter out students below min_year and declined
    department = course.course_code[:4]
    try:
        course_level = int(course.course_code[-3])
    except:
        course_level = 1
    min_year = course_level + 1

    non_declined_subquery = (
        db.session.query(TAAssignment.student_id)
        .filter(TAAssignment.course_id == course.id)
        .filter(TAAssignment.status != AssignmentStatus.Declined)
        .subquery()
    )

    applications = (
        db.session.query(TAApplication, User, StudentDepartmentPreference)
        .join(User, TAApplication.student_id == User.id)
        .outerjoin(StudentDepartmentPreference, StudentDepartmentPreference.student_id == User.id)
        .filter(TAApplication.course_id == course.id)
        .filter(User.student_year >= min_year)
        .filter(
            ~User.id.in_(
                db.session.query(TAAssignment.student_id)
                .filter(TAAssignment.course_id == course.id)
                .filter(~TAAssignment.student_id.in_(non_declined_subquery))
            )
        )
        .all()
    )

    requested_names = []
    request_record = TARequest.query.filter_by(course_id=course.id).first()
    if request_record:
        response = InstructorRequestResponse.query.filter_by(request_id=request_record.id).first()
        if response:
            raw = response.r_responses_details.get("preferred_students")
            if isinstance(raw, str):
                requested_names = [name.strip() for name in raw.split(",") if name.strip()]
            elif isinstance(raw, list):
                requested_names = raw

    # Rebuild the flat list for “Other Applicants” sidebar
    raw_applications = (
        db.session.query(TAApplication, User)
        .join(User, TAApplication.student_id == User.id)
        .filter(TAApplication.course_id == course.id)
        .all()
    )
    ta_list = [user for _, user in raw_applications]

    # Group into preference lists
    grouped = {}
    for app, student, pref in applications:
        key = (app.id, student.id)
        grouped.setdefault(key, {'app': app, 'student': student, 'prefs': []})
        if pref:
            grouped[key]['prefs'].append(pref)

    first_choices, second_choices, third_choices, no_preference = [], [], [], []
    for entry in grouped.values():
        app = entry['app']
        student = entry['student']
        prefs = entry['prefs']
        match = next((p for p in prefs if p.department_code == department), None)
        if match and match.rank == 1:
            first_choices.append((app, student, match))
        elif match and match.rank == 2:
            second_choices.append((app, student, match))
        elif match and match.rank == 3:
            third_choices.append((app, student, match))
        else:
            no_preference.append((app, student, match))

    # Build available_slots as a set
    schedules = LabSchedule.query.filter_by(course_id=course.id).all()
    available_slots = set()
    for slot in schedules:
        di = DAY_TO_INDEX.get(slot.day_of_week)
        if di is None:
            continue
        for h in range(slot.start_time.hour,
                       slot.end_time.hour + (1 if slot.end_time.minute > 0 else 0)):
            available_slots.add((di, h))

    # Load student schedules
    all_ss = StudentSchedule.query.all()
    student_schedule_map = {}
    for ss in all_ss:
        student_schedule_map.setdefault(ss.student_id, []).append({
            'day':   ss.day_of_week,  # already a string
            'start': ss.start_time.strftime('%H:%M'),
            'end':   ss.end_time.strftime('%H:%M')
        })

    # Load existing assignments for UI, including both new-style and legacy lab_section
    raw_existing = (
        db.session.query(TAAssignment, LabSchedule)
        .outerjoin(LabSchedule, and_(
            TAAssignment.course_id == LabSchedule.course_id,
            TAAssignment.lab_section == LabSchedule.section
        ))
        .filter(TAAssignment.course_id == course.id, TAAssignment.is_active == True)
        .all()
    )

    existing_assignments = []
    for assignment, lab in raw_existing:
        if assignment.assigned_day is not None and assignment.assigned_hour is not None:
            existing_assignments.append({
                'student_id': assignment.student_id,
                'day': assignment.assigned_day,
                'hour': assignment.assigned_hour,
                'status': assignment.status.value
            })
        elif lab:
            existing_assignments.append({
                'student_id': assignment.student_id,
                'day': DAY_TO_INDEX.get(lab.day_of_week),
                'hour': lab.start_time.hour,
                'status': assignment.status.value
            })
        else:
            continue

    return render_template(
        'coordinator/schedule.html',
        course=course,
        applicants=ta_list,
        available_slots=list(available_slots),

        first_choices=first_choices,
        second_choices=second_choices,
        third_choices=third_choices,
        no_preference=no_preference,

        display_year=display_year,
        student_schedules=student_schedule_map,

        existing_assignments=existing_assignments,
        requested_names=requested_names
    )

@ta_coordinators_bp.route('/applicant/<int:user_id>')
def applicant_info(user_id):
    user = User.query.get_or_404(user_id)
    return jsonify({
        "id": user.id,
        "name": f"{user.firstname} {user.lastname}",
    })


@ta_coordinators_bp.route('/applications/<int:application_id>/deactivate', methods=['POST'])
def deactivate_application(application_id):
    application = TAApplication.query.get_or_404(application_id)
    application.is_active = False
    db.session.commit()
    return redirect(request.referrer or url_for('ta_coordinator.dashboard'))


@ta_coordinators_bp.route('/applications/<int:application_id>/activate', methods=['POST'])
def activate_application(application_id):
    application = TAApplication.query.get_or_404(application_id)
    course = Course.query.get_or_404(application.course_id)
    request = TARequest.query.filter_by(course_id=course.id).first()
    assignments = TAAssignment.query.filter_by(course_id=course.id).all()

    application.is_active = True
    course.is_active = True

    if request:
        request.is_active = True

    for assign in assignments:
        assign.is_active = True


@ta_coordinators_bp.route('/request/course/<int:course_id>/deactivate', methods=['POST'])
def deactivate_request(course_id):
    course = Course.query.get_or_404(course_id)
    ta_request = TARequest.query.filter_by(course_id=course_id).first()
    applications = TAApplication.query.filter_by(course_id=course_id).all()
    assignments = TAAssignment.query.filter_by(course_id=course_id).all()

    course.is_active = False
    if ta_request:
        ta_request.is_active = False
    for app in applications:
        app.is_active = False
    for assign in assignments:
        assign.is_active = False

    db.session.commit()
    return redirect(flask_request.referrer or url_for('ta_coordinator.dashboard'))



@ta_coordinators_bp.route('/request/course/<int:course_id>/activate', methods=['POST'])
def activate_request(course_id):
    course = Course.query.get_or_404(course_id)
    ta_request = TARequest.query.filter_by(course_id=course_id).first()
    applications = TAApplication.query.filter_by(course_id=course_id).all()
    assignments = TAAssignment.query.filter_by(course_id=course_id).all()

    course.is_active = True
    if ta_request:
        ta_request.is_active = True
    for app in applications:
        app.is_active = True
    for assign in assignments:
        assign.is_active = True

    db.session.commit()
    return redirect(flask_request.referrer or url_for('ta_coordinator.dashboard'))


@ta_coordinators_bp.route('/manage-term', methods=['POST'])
def manage_term():
    action     = request.form.get('action')
    term_code  = request.form.get('term_code', '').strip()
    term_name  = request.form.get('term_name', '').strip()
    start_str  = request.form.get('start_date')
    end_str    = request.form.get('end_date')

    # 1) Parse dates
    try:
        start_date = datetime.strptime(start_str, "%Y-%m-%d").date()
        end_date   = datetime.strptime(end_str,   "%Y-%m-%d").date()
    except (ValueError, TypeError):
        flash("Invalid date format.", "danger")
        return redirect(url_for('ta_coordinator.terms_courses'))

    # 2) Basic format checks on code/name
    if not term_code or not term_name:
        flash("Term code and name cannot be blank.", "danger")
        return redirect(url_for('ta_coordinator.terms_courses'))

    if len(term_code) != 6:
        flash("Term code must be 6 characters (e.g. 2025W1).", "danger")
        return redirect(url_for('ta_coordinator.terms_courses'))

    match = re.match(r"^(\d{4})(W1|W2|S1|S2)$", term_code)
    if not match:
        flash("Invalid term code format. Use e.g. '2025W1', '2026S2'.", "danger")
        return redirect(url_for('ta_coordinator.terms_courses'))

    code_year = int(match.group(1))
    suffix    = match.group(2)

    # 3) Year consistency
    if start_date.year != code_year or end_date.year != code_year:
        flash("Dates must fall in the same year as the term code.", "danger")
        return redirect(url_for('ta_coordinator.terms_courses'))

    # 4) UBCO term‐window enforcement
    windows = {
        'W1': ((9,1),  (12,31)),  # Sep 1–Dec 31
        'W2': ((1,1),  (4,30)),   # Jan 1–Apr 30
        'S1': ((5,1),  (6,30)),   # May 1–Jun 30
        'S2': ((7,1),  (8,31)),   # Jul 1–Aug 31
    }
    (min_m,min_d),(max_m,max_d) = windows[suffix]
    if (start_date.month, start_date.day) < (min_m,min_d) or \
       (end_date.month,   end_date.day)   > (max_m,max_d):
        flash(
          f"For {suffix}, start must be ≥ {min_m:02d}/{min_d:02d} and end ≤ {max_m:02d}/{max_d:02d}.",
          "danger"
        )
        return redirect(url_for('ta_coordinator.terms_courses'))

    # 5) Now do the requested action
    if action == 'add_term':
        if Term.query.get(term_code):
            flash("This term already exists.", "danger")
        else:
            db.session.add(Term(
                code       = escape(term_code),
                name       = escape(term_name),
                start_date = start_date,
                end_date   = end_date,
                is_active  = True
            ))
            flash(f"Term {term_code} added.", "success")

    elif action == 'edit_term':
        orig = request.form.get('original_code')
        term = Term.query.get(orig)
        if not term:
            flash("Term not found.", "danger")
        else:
            term.code       = escape(term_code)
            term.name       = escape(term_name)
            term.start_date = start_date
            term.end_date   = end_date
            flash(f"Term {term_code} updated.", "success")

    elif action == 'toggle_term':
        term = Term.query.get(term_code)
        if term:
            term.is_active = not term.is_active
            state = "activated" if term.is_active else "deactivated"
            flash(f"Term {term.code} {state}.", "info")
        else:
            flash("Term not found.", "danger")

    else:
        flash("Unknown action.", "warning")

    db.session.commit()
    return redirect(url_for('ta_coordinator.terms_courses'))

@ta_coordinators_bp.route('/terms-courses')
def terms_courses():
    # 1. fetch persisted terms matching UBCO pattern
    VALID = r'^\d{4}(W1|W2|S1|S2)$'
    stored = { t.code: t for t in Term.query
               .filter(Term.code.op('regexp')(VALID))
               .all() }

    # 2. build a 3-year rolling window of all term codes (existing or placeholders)
    windows = {
      'W1': ((9,1),(12,31)), 'W2': ((1,1),(4,30)),
      'S1': ((5,1),(6,30)), 'S2': ((7,1),(8,31)),
    }
    this_year = date.today().year
    all_terms = []
    for y in range(this_year, this_year + 3):
        for suffix in ('W1','W2','S1','S2'):
            code = f"{y}{suffix}"
            if code in stored:
                all_terms.append(stored[code])
            else:
                mn, mx = windows[suffix]
                # placeholder (non-persisted)
                all_terms.append(Term(
                    code       = code,
                    name       = {
                        'W1':'Winter 1 (Fall)','W2':'Winter 2 (Jan–Apr)',
                        'S1':'Summer 1 (May–Jun)','S2':'Summer 2 (Jul–Aug)'
                    }[suffix] + f" {y}",
                    start_date = date(y, mn[0], mn[1]),
                    end_date   = date(y, mx[0], mx[1]),
                    is_active  = False,
                ))

    # 3. pull all instructors (role-filtered)
    instructors = (
        db.session.query(User)
        .join(User.roles)
        .filter(Role.name == 'Instructor')
        .order_by(User.lastname)
        .all()
    )

    # 4. courses + categories for dropdowns
    courses    = Course.query.order_by(Course.course_code).all()
    categories = sorted(
      {c.category for c in courses if c.category} |
      {"Computer Science","Mathematics","Physics","Statistics","Data"}
    )

    return render_template(
        'coordinator/terms_courses.html',
        terms       = all_terms,
        courses     = courses,
        instructors = instructors,
        categories  = categories
    )

@ta_coordinators_bp.route('/manage-course', methods=['POST'])
def manage_course():
    action         = request.form.get('action')
    raw_code       = request.form.get('course_code','').strip().upper()
    raw_title      = request.form.get('course_title','').strip()
    raw_section    = request.form.get('course_section','').strip()
    raw_term       = request.form.get('course_term','').strip()
    raw_category   = request.form.get('course_category','').strip()
    raw_instructor = request.form.get('instructor_id','').strip()

    if action in ('add_course', 'edit_course'):
            if not re.match(r'^[A-Z]{4}\d{3}$', raw_code):
                flash("Course code must be 4 letters followed by 3 digits (e.g. COSC101).", "danger")
                return redirect(url_for('ta_coordinator.terms_courses'))

            if not re.match(r'^\d{3}$', raw_section):
                flash("Section must be exactly 3 digits (e.g. 001).", "danger")
                return redirect(url_for('ta_coordinator.terms_courses'))

    ALLOWED = ("COSC","DATA","MATH","PHYS","STAT")
    prefix_to_category = {
        'COSC': 'Computer Science',
        'DATA': 'Data Science',
        'MATH': 'Mathematics',
        'PHYS': 'Physics',
        'STAT': 'Statistics'
    }

    if action == 'add_course':
        # 1) non-empty
        if not (raw_code and raw_title and raw_section):
            flash("Course code, title, and section cannot be blank.", "danger")
            return redirect(url_for('ta_coordinator.terms_courses'))

        # 2) prefix check
        if not raw_code.startswith(ALLOWED):
            flash("Only COSC, DATA, MATH, PHYS or STAT courses are supported.", "danger")
            return redirect(url_for('ta_coordinator.terms_courses'))

        # 3) category coherence
        prefix = raw_code[:4]
        expect = prefix_to_category.get(prefix)
        if expect and raw_category != expect:
            flash(f"{prefix} courses must be categorized as “{expect}.”", "danger")
            return redirect(url_for('ta_coordinator.terms_courses'))

        # 4) duplicate
        if Course.query.filter_by(
            course_code=raw_code,
            section=raw_section,
            term=raw_term
        ).first():
            flash("This course/section already exists for that term.", "danger")
            return redirect(url_for('ta_coordinator.terms_courses'))

        # 5) create
        new_course = Course(
            course_code   = raw_code,
            title         = raw_title,
            term          = raw_term,
            section       = raw_section,
            category      = raw_category,
            instructor_id = int(raw_instructor) if raw_instructor.isdigit() else None
        )
        db.session.add(new_course)
        flash(f"Course {raw_code} added successfully.", "success")

    elif action == 'edit_course':
        # 1) non-empty
        if not (raw_code and raw_title and raw_section):
            flash("Course code, title, and section cannot be blank.", "danger")
            return redirect(url_for('ta_coordinator.terms_courses'))

        # 2) prefix check
        if not raw_code.startswith(ALLOWED):
            flash("Only COSC, DATA, MATH, PHYS or STAT courses are supported.", "danger")
            return redirect(url_for('ta_coordinator.terms_courses'))

        # 3) category coherence
        prefix = raw_code[:4]
        expect = prefix_to_category.get(prefix)
        if expect and raw_category != expect:
            flash(f"{prefix} courses must be categorized as “{expect}.”", "danger")
            return redirect(url_for('ta_coordinator.terms_courses'))

        # 4) load the course we’re editing
        course = Course.query.get(request.form.get('course_id'))
        if not course:
            flash("Course not found.", "danger")
            return redirect(url_for('ta_coordinator.terms_courses'))

        # 5) DUPLICATE-CHECK: is there another course with same code/term/section?
        existing = (
            Course.query
                .filter_by(
                    course_code=raw_code,
                    term       =raw_term,
                    section    =raw_section
                )
                .filter(Course.id != course.id)   # ignore the record we’re editing
                .first()
        )
        if existing:
            flash("This course/section already exists for that term.", "danger")
            return redirect(url_for('ta_coordinator.terms_courses'))

        # 6) now safe to update
        course.course_code   = raw_code
        course.title         = raw_title
        course.term          = raw_term
        course.section       = raw_section
        course.category      = raw_category
        course.instructor_id = int(raw_instructor) if raw_instructor.isdigit() else None
        flash(f"Course {raw_code} updated successfully.", "success")


    elif action == 'toggle_course':
        course = Course.query.get(request.form.get('course_id'))
        if not course:
            flash("Course not found.", "danger")
        else:
            course.is_active = not course.is_active
            state = "activated" if course.is_active else "deactivated"
            flash(f"Course {course.course_code} has been {state}.", "info")

    else:
        flash("Unknown action.", "warning")

    db.session.commit()
    return redirect(url_for('ta_coordinator.terms_courses'))

@ta_coordinators_bp.route('/save-schedule/<int:course_id>', methods=['POST'])
def save_schedule(course_id):
    if not current_user.has_role('scheduler'):
        abort(403)

    data = request.get_json() or []

    # build slot → lab_section mapping
    schedules = LabSchedule.query.filter_by(course_id=course_id).all()
    slot_to_section = {}
    for lab in schedules:
        di = DAY_TO_INDEX.get(lab.day_of_week)
        if di is None:
            continue
        st = lab.start_time.hour
        et = lab.end_time.hour + (1 if lab.end_time.minute > 0 else 0)
        for h in range(st, et):
            slot_to_section[(di, h)] = lab.section

    # collect all sections that should now exist
    wanted_sections = {
        slot_to_section.get((int(entry['day']), int(entry['hour'])),
                           f"{entry['day']}_{entry['hour']}")
        for entry in data
    }
    student_id = ""
    # upsert each assignment by slot
    for entry in data:
        sid = int(entry['student_id'])
        student_id = int(entry['student_id'])
        day = int(entry['day'])
        hr  = int(entry['hour'])
        sec = slot_to_section.get((day, hr), f"{day}_{hr}")

        assign = TAAssignment.query.filter_by(
            course_id=course_id,
            lab_section=sec
        ).first()

        if assign:
            if assign.status in [AssignmentStatus.Accepted, AssignmentStatus.Pending]:
                continue
            assign.student_id            = sid
            assign.assigned_day          = day
            assign.assigned_hour         = hr
            assign.scheduler_id          = current_user.id
            assign.staff_email           = current_user.email
            assign.assignment_start_date = date.today()
            assign.status                = 'Pending'
        else:
            db.session.add(TAAssignment(
                course_id             = course_id,
                lab_section           = sec,
                student_id            = sid,
                assigned_day          = day,
                assigned_hour         = hr,
                scheduler_id          = current_user.id,
                staff_email           = current_user.email,
                assignment_start_date = date.today(),
                assignment_end_date   = date.today(),
                is_active             = True,
                auto_expire           = False,
                expired_by_admin      = False,
                status                = 'Pending'
            ))

    # remove any old assignments the user cleared out
    TAAssignment.query.filter(
        TAAssignment.course_id == course_id,
        ~TAAssignment.lab_section.in_(wanted_sections),
        TAAssignment.status == AssignmentStatus.Declined
    ).delete(synchronize_session='fetch')

    course = Course.query.get(course_id)
    student = User.query.get(student_id)
    db.session.commit()
    log_action(
        current_user.id,
        datetime.now(PACIFIC),
        ActionType.ASSIGNMENT,
        f"Student \"ID{student.id}: {student.firstname} {student.lastname}\" was offered a TA position for {course.course_code} - {course.title}."
    )
    return jsonify(success=True)


@ta_coordinators_bp.route('/applicant/details/<int:user_id>')
def applicant_info_details(user_id):
    user = User.query.get_or_404(user_id)
    pic = user.profile_picture_data or b''
    return jsonify({
        "id": user.id,
        "firstname": user.firstname,
        "lastname":  user.lastname,
        "email":     user.email,
        "student_number": user.student_number,
        "student_program": user.student_program,
        "student_year":    user.student_year,
        "profile_picture": base64.b64encode(pic).decode('ascii'),
        "created_at":      user.created_at.isoformat(),
        "active":          user.active
    })

def paginate(items, page, per_page):
    total = len(items)
    start = (page - 1) * per_page
    end = start + per_page
    return items[start:end], total
