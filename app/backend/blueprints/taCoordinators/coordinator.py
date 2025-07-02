from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.extensions import db
from app.models import InstructorRequestQuestion, InstructorRequestResponse, User, Course, TARequest, TAApplication, ApplicationStatus, LabSchedule, CourseSchedule, TAAssignment
from flask_login import current_user
from datetime import date, datetime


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


# Terms and Courses Management Routes
@ta_coordinators_bp.route('/terms-courses')
def terms_courses():
    """Display page for managing academic terms and course offerings"""
    
    # Initialize session data if not exists
    if 'terms_data' not in session:
        session['terms_data'] = {
            '2024W2': {'code': '2024W2', 'name': 'Fall 2024', 'start_date': '2024-09-01', 'end_date': '2024-12-15', 'is_active': False},
            '2025W1': {'code': '2025W1', 'name': 'Winter 2025', 'start_date': '2025-01-01', 'end_date': '2025-04-30', 'is_active': True},
            '2025S': {'code': '2025S', 'name': 'Summer 2025', 'start_date': '2025-05-01', 'end_date': '2025-08-31', 'is_active': True},
            '2025W2': {'code': '2025W2', 'name': 'Fall 2025', 'start_date': '2025-09-01', 'end_date': '2025-12-15', 'is_active': True}
        }
    
    # Get terms from session
    hardcoded_terms = list(session['terms_data'].values())
    
    # Hardcoded course categories
    hardcoded_categories = [
        'Computer Science',
        'Mathematics',
        'Physics',
        'Chemistry',
        'Biology',
        'Engineering',
        'Business',
        'Economics',
        'Psychology',
        'English'
    ]
    
    # Get actual courses from database
    courses = (
        db.session.query(Course, User)
        .outerjoin(User, Course.instructor_id == User.id)
        .all()
    )
    
    # Format courses for template
    formatted_courses = []
    for course, instructor in courses:
        formatted_courses.append({
            'id': course.id,
            'course_code': course.course_code,
            'title': course.title,
            'term': course.term,
            'section': course.section,
            'category': course.category,
            'instructor_id': course.instructor_id,
            'instructor': instructor,
            'is_active': course.is_active
        })
    
    # Get instructors from database (users with instructor role)
    instructors = (
        db.session.query(User)
        .join(User.roles)
        .filter(User.roles.any(role_name='instructor'))
        .all()
    )
    
    return render_template(
        'coordinator/terms_courses.html',
        terms=hardcoded_terms,
        courses=formatted_courses,
        categories=hardcoded_categories,
        instructors=instructors
    )


@ta_coordinators_bp.route('/manage-term', methods=['POST'])
def manage_term():
    """Handle term management actions (add, edit, toggle)"""
    action = request.form.get('action')
    
    if action == 'add_term':
        term_code = request.form.get('term_code')
        term_name = request.form.get('term_name')
        start_date = request.form.get('start_date')
        end_date = request.form.get('end_date')
        
        # Initialize session if not exists
        if 'terms_data' not in session:
            session['terms_data'] = {}
            
        # Add new term to session
        session['terms_data'][term_code] = {
            'code': term_code,
            'name': term_name,
            'start_date': start_date,
            'end_date': end_date,
            'is_active': True
        }
        session.modified = True
        flash(f'Term {term_code} - {term_name} has been added successfully!', 'success')
        
    elif action == 'edit_term':
        original_code = request.form.get('original_code')
        term_code = request.form.get('term_code')
        term_name = request.form.get('term_name')
        start_date = request.form.get('start_date')
        end_date = request.form.get('end_date')
        
        # Update term in session
        if 'terms_data' in session and original_code in session['terms_data']:
            # If term code changed, remove old entry and add new one
            if original_code != term_code:
                old_status = session['terms_data'][original_code]['is_active']
                del session['terms_data'][original_code]
                session['terms_data'][term_code] = {
                    'code': term_code,
                    'name': term_name,
                    'start_date': start_date,
                    'end_date': end_date,
                    'is_active': old_status
                }
            else:
                # Update existing entry
                session['terms_data'][term_code].update({
                    'name': term_name,
                    'start_date': start_date,
                    'end_date': end_date
                })
            session.modified = True
            flash(f'Term {term_code} - {term_name} has been updated successfully!', 'success')
        else:
            flash('Term not found!', 'error')
        
    elif action == 'toggle_term':
        term_code = request.form.get('term_code')
        
        # Toggle the term status in session
        if 'terms_data' in session and term_code in session['terms_data']:
            session['terms_data'][term_code]['is_active'] = not session['terms_data'][term_code]['is_active']
            session.modified = True  # Mark session as modified to save changes
            
            status = 'activated' if session['terms_data'][term_code]['is_active'] else 'deactivated'
            flash(f'Term {term_code} has been {status} successfully!', 'success')
        else:
            flash('Term not found!', 'error')
    
    return redirect(url_for('ta_coordinator.terms_courses'))


@ta_coordinators_bp.route('/manage-course', methods=['POST'])
def manage_course():
    """Handle course management actions (add, edit, toggle)"""
    action = request.form.get('action')
    
    if action == 'add_course':
        course_code = request.form.get('course_code')
        course_title = request.form.get('course_title')
        course_term = request.form.get('course_term')
        course_section = request.form.get('course_section')
        course_category = request.form.get('course_category')
        instructor_id = request.form.get('instructor_id')
        
        # Check if course already exists
        existing_course = Course.query.filter_by(
            course_code=course_code,
            term=course_term,
            section=course_section
        ).first()
        
        if existing_course:
            flash(f'Course {course_code} {course_section} for {course_term} already exists!', 'error')
        else:
            # Create new course
            new_course = Course(
                course_code=course_code,
                title=course_title,
                term=course_term,
                section=course_section,
                category=course_category,
                instructor_id=int(instructor_id) if instructor_id else None,
                is_active=True
            )
            
            db.session.add(new_course)
            db.session.commit()
            
            flash(f'Course {course_code} - {course_title} has been added successfully!', 'success')
            
    elif action == 'edit_course':
        course_id = request.form.get('course_id')
        course_code = request.form.get('course_code')
        course_title = request.form.get('course_title')
        course_term = request.form.get('course_term')
        course_section = request.form.get('course_section')
        course_category = request.form.get('course_category')
        instructor_id = request.form.get('instructor_id')
        
        # Get and update course
        course = Course.query.get(course_id)
        if course:
            course.course_code = course_code
            course.title = course_title
            course.term = course_term
            course.section = course_section
            course.category = course_category
            course.instructor_id = int(instructor_id) if instructor_id else None
            
            db.session.commit()
            flash(f'Course {course_code} - {course_title} has been updated successfully!', 'success')
        else:
            flash('Course not found!', 'error')
            
    elif action == 'toggle_course':
        course_id = request.form.get('course_id')
        
        course = Course.query.get(course_id)
        if course:
            course.is_active = not course.is_active
            db.session.commit()
            
            status = 'activated' if course.is_active else 'deactivated'
            flash(f'Course {course.course_code} has been {status} successfully!', 'success')
        else:
            flash('Course not found!', 'error')
    
    return redirect(url_for('ta_coordinator.terms_courses'))

