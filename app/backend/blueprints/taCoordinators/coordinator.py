from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.extensions import db
from app.models import Term,InstructorRequestQuestion, InstructorRequestResponse, User, Course, TARequest, TAApplication, ApplicationStatus, LabSchedule, CourseSchedule, TAAssignment
from flask_login import current_user
from datetime import date, datetime
from markupsafe import escape
import re

ta_coordinators_bp = Blueprint('ta_coordinator', __name__, url_prefix='/coordinator')

# Coordinator Dashboard showing course requests and applications summary
@ta_coordinators_bp.route('/')
def dashboard():
    courses = (
        db.session.query(Course, User, TARequest)
        .join(User, Course.instructor_id == User.id)
        .outerjoin(TARequest, TARequest.course_id == Course.id)
        .all()
    )

    applications = (
        db.session.query(TAApplication, User, Course)
        .join(User, TAApplication.student_id == User.id)
        .join(Course, TAApplication.course_id == Course.id)
        .all()
    )

    no_applications_count = (
        db.session.query(Course)
        .outerjoin(TAApplication, TAApplication.course_id == Course.id)
        .filter(TAApplication.id.is_(None))
        .count()
    )

    declined_applications_count = (
        db.session.query(TAApplication)
        .filter(TAApplication.status == ApplicationStatus.Rejected)
        .count()
    )

    return render_template(
        'ta_coordinator_dashboard.html',
        courses=courses,
        applications=applications,
        no_applications_count=no_applications_count,
        declined_applications_count=declined_applications_count
    )

# View assignment details for a specific course, including instructor request and candidates
@ta_coordinators_bp.route('/assignments/<int:course_id>')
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
def request_details(course_id):
    course = Course.query.get_or_404(course_id)
    instructor = User.query.get(course.instructor_id)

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
            "Does the student need to have taken the course before": "prior_course_taken",
            "Minimum Grade Point Average": "minimum_grade",
            "Minimum Grade in This Course": "minimum_grade_in_course",
            "How recently should the TA have taken this course?": "course_taken_within",
            "Required Academic Level": "academic_level",
            "Is previous TA Experience Preferred?": "ta_experience_preferred",
            "Specific students you would like to request:": "preferred_students",
            "Minimum TA Rating": "minimum_ta_rating",
            "Preferred TA Roles:": "preferred_roles"
        }

        for response, question in responses:
            answer = response.r_responses_details.get("answer", "")
            mapped_key = question_map.get(question.question_text)
            if mapped_key:
                request_data[mapped_key] = answer

    return render_template(
        'coordinator/request_details.html',
        course=course,
        instructor=instructor,
        request=request_data
    )
  

# Delete a student TA application
@ta_coordinators_bp.route('/applications/<int:application_id>')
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
        .all()
    )

    declined_assignments = (
        db.session.query(TAAssignment)
        .filter(TAApplication.status == ApplicationStatus.Rejected)
        .all()
    )

    return render_template(
        'coordinator/issue_board.html',
        no_applicants=no_applicants,
        declined_assignments=declined_assignments
    )


@ta_coordinators_bp.route('/manage-term', methods=['POST'])
def manage_term():
    action = request.form.get('action')
    
    # Sanitize inputs
    term_code = request.form['term_code'].strip()
    term_name = request.form['term_name'].strip()
    start_date = request.form['start_date']
    end_date = request.form['end_date']

    # Term format validation
    VALID_TERM_REGEX = re.compile(r"^\d{4}(S[12]|W[12])$")

    if not VALID_TERM_REGEX.match(term_code):
        flash("Invalid term code. Use format like '2025S1', '2025S2', '2025W1', or '2026W2'.", "danger")
        return redirect(url_for('ta_coordinator.terms_courses'))

    # Empty input check
    if not term_code or not term_name:
        flash("Term code and name cannot be empty or whitespace.", "danger")
        return redirect(url_for('ta_coordinator.terms_courses'))

    # Date logic check
    if start_date > end_date:
        flash("Start date cannot be after end date.", "danger")
        return redirect(url_for('ta_coordinator.terms_courses'))

    if action == 'add_term':
        if Term.query.get(term_code):
            flash("This term already exists.", "danger")
            return redirect(url_for('ta_coordinator.terms_courses'))

        term = Term(
            code=str(escape(term_code)),
            name=str(escape(term_name)),
            start_date=start_date,
            end_date=end_date,
            is_active=True
        )
        db.session.add(term)
        flash(f"Term {term.code} added successfully.", 'success')

    elif action == 'edit_term':
        original_code = request.form.get('original_code')
        term = Term.query.get(original_code)
        if term:
            term.code = str(escape(term_code))
            term.name = str(escape(term_name))
            term.start_date = start_date
            term.end_date = end_date
            flash(f"Term {term.code} updated successfully.", 'success')
        else:
            flash(f"Term not found.", 'danger')

    elif action == 'toggle_term':
        term = Term.query.get(term_code)
        if term:
            term.is_active = not term.is_active
            status = "activated" if term.is_active else "deactivated"
            flash(f"Term {term.code} has been {status}.", 'info')
        else:
            flash(f"Term not found.", 'danger')

    db.session.commit()
    return redirect(url_for('ta_coordinator.terms_courses'))


@ta_coordinators_bp.route('/terms-courses')
def terms_courses():
    terms = Term.query.order_by(Term.start_date).all()
    courses = Course.query.order_by(Course.course_code).all()
    instructors = User.query.filter(User.roles.any(role_name="Instructor")).all()

    # Get distinct categories from DB (or fallback to default)
    default_categories = ["Computer Science", "Mathematics", "Physics", "Statistics"]
    existing = set(course.category for course in courses if course.category)
    categories = sorted(existing.union(default_categories))

    return render_template(
        'coordinator/terms_courses.html',
        terms=terms,
        courses=courses,
        instructors=instructors,
        categories=categories
    )


@ta_coordinators_bp.route('/manage-course', methods=['POST'])
def manage_course():
    action = request.form.get('action')
    
    # Sanitize and validate inputs
    course_code = str(escape(course_code))
    title = str(escape(title))
    section = str(escape(section))
    term = str(escape(term))
    category = str(escape(category))

    
    if action == 'add_course':
        if Course.query.filter_by(course_code=course_code, section=section, term=term).first():
            flash("This course with the same section already exists for that term.", "danger")
            return redirect(url_for('ta_coordinator.terms_courses'))

    if not course_code or not title or not section:
        flash("Course code, title, and section cannot be empty or just whitespace.", "danger")
        return redirect(url_for('ta_coordinator.terms_courses'))
    if not course_code.startswith("COSC"):
        flash("Only COSC (Computer Science) courses are supported.", "danger")
        return redirect(url_for('ta_coordinator.terms_courses'))


    # Escape for safety
    course_code = escape(course_code)
    title = escape(title)
    section = escape(section)
    term = escape(term)
    category = escape(category)
    instructor_id = int(instructor_id) if instructor_id.isdigit() else None

    if action == 'add_course':
        new_course = Course(
            course_code=course_code,
            title=title,
            term=term,
            section=section,
            category=category,
            instructor_id=instructor_id,
            is_active=True
        )
        db.session.add(new_course)
        flash(f"Course {new_course.course_code} added successfully.", 'success')

    elif action == 'edit_course':
        course = Course.query.get(request.form['course_id'])
        if course:
            course.course_code = course_code
            course.title = title
            course.term = term
            course.section = section
            course.category = category
            course.instructor_id = instructor_id
            flash(f"Course {course.course_code} updated successfully.", 'success')
        else:
            flash(f"Course not found.", 'danger')

    elif action == 'toggle_course':
        course = Course.query.get(request.form['course_id'])
        if course:
            course.is_active = not course.is_active
            status = "activated" if course.is_active else "deactivated"
            flash(f"Course {course.course_code} has been {status}.", 'info')
        else:
            flash("Course not found.", 'danger')

    db.session.commit()
    return redirect(url_for('ta_coordinator.terms_courses'))
