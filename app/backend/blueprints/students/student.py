from flask import Blueprint, redirect, render_template, request, url_for, abort, session, flash
from flask_security import auth_required, current_user
from app.models import (
    ApplicationStatus,
    AssignmentStatus,
    Course,
    DayOfWeek,
    LabSchedule,
    StudentAvailability,
    TAApplication,
    TAAssignment,
    User,
    TARequest,
    InstructorRequestResponse,
    InstructorRequestQuestion,
    CourseSchedule,
    StudentProfile,
)

from app.extensions import db
from sqlalchemy.orm import aliased
from datetime import datetime, timedelta,date
import json
from app.backend.notifications_service import notify_user

students_bp = Blueprint('students', __name__, url_prefix='/students')

@students_bp.before_request
def before_students_request():
    auth_required('session', 'token')

    if not current_user.has_role('student'):
        abort(403)
    else:
        session['current_role'] = 'student'


@students_bp.route('/dashboard')
def student_dashboard():
    session['current_role'] = 'student'

    courses = (
        db.session.query(Course, User)
        .join(User, Course.instructor_id == User.id)
        .join(TARequest, Course.id == TARequest.course_id)
        .filter(Course.is_active == True, TARequest.is_active == True, TARequest.status != 'Filled')
        .all()
    )

    course_data = []
    for course, instructor in courses:
        course_data.append({
            'id': course.id,
            'course_code': course.course_code,
            'title': course.title,
            'instructor': f"{instructor.firstname} {instructor.lastname}",
            'eligible': True  # placeholder eligibility
        })

    return render_template('student/student_dashboard.html', courses=course_data)



@students_bp.route('/apply/<int:course_id>', methods=['POST'])
def apply_to_course(course_id):

    student_id = current_user.id

    course = Course.query.get_or_404(course_id)
    if not course.is_active:
        return "This course is no longer accepting applications.", 403

    new_application = TAApplication(
        student_id=student_id,
        course_id=course_id,
        status='Pending',
        application_date=datetime.now()
    )

    db.session.add(new_application)


    notify_user(student_id, f"Application submitted for {course.course_code}.",
                url_for('students.view_position', course_id=course_id))

    return redirect(url_for('students.student_dashboard'))


@students_bp.route('/position/<int:course_id>')
def view_position(course_id):
    student_id = current_user.id
    course = (
        db.session.query(Course, User)
        .join(User, Course.instructor_id == User.id)
        .filter(Course.id == course_id, Course.is_active == True)
        .first()
    )

    if not course:
        return "Course not found", 404

    course_obj, instructor = course

    request_record = TARequest.query.filter_by(course_id=course_id).first()
    request_data = {}

    if request_record:
        response_record = InstructorRequestResponse.query.filter_by(request_id=request_record.id).first()
        if response_record:
            details = response_record.r_responses_details or {}
            request_data = {
                "num_requested_tas": details.get("num_tas"),
                "minimum_grade": details.get("min_grade"),
                "academic_level": details.get("academic_level"),
                "ta_experience_preferred": details.get("has_tad_before"),
                "preferred_students": details.get("preferred_students"),
                "course_taken_within": details.get("how_recent"),
                "minimum_ta_rating": details.get("min_rating"),
                "prior_course_taken": details.get("must_have_taken"),
            }

        request_data["application_deadline"] = request_record.application_deadline


    has_applied = (
        TAApplication.query
        .filter_by(student_id=student_id, course_id=course_id)
        .filter(TAApplication.status == ApplicationStatus.Pending)
        .first()
    )

    application = TAApplication.query.filter_by(student_id=student_id, course_id=course_id).first()

    # fetch all lab assignments
    assignment_rows = (
        db.session.query(TAAssignment, LabSchedule)
        .outerjoin(LabSchedule, (LabSchedule.course_id == TAAssignment.course_id) & (LabSchedule.section == TAAssignment.lab_section))
        .filter(TAAssignment.student_id == student_id)
        .filter(TAAssignment.course_id == course_id)
        .all()
    )

    assignments = [{
        'assignment_id': a.id,
        'lab_section': a.lab_section,
        'status': a.status.name,
        'lab_day': lab.day_of_week.name if lab else 'N/A',
        'lab_time': f"{lab.start_time.strftime('%H:%M')} - {lab.end_time.strftime('%H:%M')}" if lab else 'N/A'
    } for a, lab in assignment_rows]

    has_pending_offer = any(a['status'] == 'Pending' for a in assignments)



    course_data = {
        'id': course_obj.id,
        'course_code': course_obj.course_code,
        'title': course_obj.title,
        'instructor': f"{instructor.firstname} {instructor.lastname}",
        'description': 'We can change this later if we put this in',
        'has_applied': has_applied is not None,
        'assigned_status': 'Pending' if has_pending_offer else None,
        'application_status': application.status.name if application else None,
        'application_id': application.id if application else None,
        'assignments': assignments,
        **request_data
    }


    return render_template(
        'student/view_position.html',
        course=course_data,
        assignments=assignments
    )


@students_bp.route('/home')
def candidate_home():
    student_id = current_user.id
    AssignmentAlias = aliased(TAAssignment)

    pending_applications = (
        db.session.query(TAApplication, Course, User)
        .join(Course, TAApplication.course_id == Course.id)
        .join(User, Course.instructor_id == User.id)
        .outerjoin(AssignmentAlias, (AssignmentAlias.course_id == Course.id) & (AssignmentAlias.student_id == student_id))
        .filter(TAApplication.student_id == student_id)
        .filter(TAApplication.status == ApplicationStatus.Pending)
        .filter(AssignmentAlias.id.is_(None))
        .filter(TAApplication.is_active == True)
        .filter(Course.is_active == True)
        .all()
    )

    application_data = []
    for app, course, instructor in pending_applications:
        application_data.append({
            'id': app.id,
            'course_id': course.id,
            'course_code': course.course_code,
            'title': course.title,
            'instructor': f"{instructor.firstname} {instructor.lastname}",
            'status': app.status.name,
            'date': app.application_date.strftime('%Y-%m-%d')
        })

    active_assignments = (
        db.session.query(TAAssignment, Course, User, LabSchedule)
        .join(Course, TAAssignment.course_id == Course.id)
        .join(User, Course.instructor_id == User.id)
        .outerjoin(LabSchedule, (LabSchedule.course_id == Course.id) & (LabSchedule.section == TAAssignment.lab_section))
        .filter(TAAssignment.student_id == student_id)
        .filter(TAAssignment.status.in_(['Pending', 'Accepted', 'Confirmed']))
        .filter(TAAssignment.is_active == True)
        .filter(Course.is_active == True)
        .all()
    )

    task_data = []
    for assignment, course, instructor, lab in active_assignments:
        lab_day = lab.day_of_week.name if lab else "N/A"
        lab_time = f"{lab.start_time.strftime('%H:%M')} - {lab.end_time.strftime('%H:%M')}" if lab else "N/A"

        task_data.append({
            'course_id': course.id,
            'course_code': course.course_code,
            'title': course.title,
            'lab_section': assignment.lab_section,
            'instructor': f"{instructor.firstname} {instructor.lastname}",
            'lab_day': lab_day,
            'lab_time': lab_time,
            'status': assignment.status.name
        })

    declined_assignments = (
        db.session.query(TAAssignment, Course, User, LabSchedule)
        .join(Course, TAAssignment.course_id == Course.id)
        .join(User, Course.instructor_id == User.id)
        .outerjoin(LabSchedule, (LabSchedule.course_id == Course.id) & (LabSchedule.section == TAAssignment.lab_section))
        .filter(TAAssignment.student_id == student_id)
        .filter(TAAssignment.status == 'Declined')
        .filter(TAAssignment.is_active == True)
        .filter(Course.is_active == True)
        .all()
    )

    declined_data = []
    for assignment, course, instructor, lab in declined_assignments:
        lab_day = lab.day_of_week.name if lab else "N/A"
        lab_time = f"{lab.start_time.strftime('%H:%M')} - {lab.end_time.strftime('%H:%M')}" if lab else "N/A"

        declined_data.append({
            'course_id': course.id,
            'course_code': course.course_code,
            'title': course.title,
            'lab_section': assignment.lab_section,
            'instructor': f"{instructor.firstname} {instructor.lastname}",
            'lab_day': lab_day,
            'lab_time': lab_time,
            'status': assignment.status.name
        })


    return render_template(
    'student/candidate_home.html',
    applications=application_data,
    tasks=task_data,
    declined=declined_data
)


@students_bp.route('/build-profile', methods=['GET'])
def build_profile():

    """Display and handle build profile page"""
    
    if request.method == 'POST':
        # Get form data
        profile_data = {
            'name': request.form.get('name'),
            'email': request.form.get('email'),
            'student_number': request.form.get('student_number'),
            'employee_id': request.form.get('employee_id'),
            'year_of_study': request.form.get('year_of_study'),
            'program': request.form.get('program'),
            'degree': request.form.get('degree'),
            'faculty': request.form.get('faculty'),
            'first_preference': request.form.get('first_preference'),
            'second_preference': request.form.get('second_preference'),
            'third_preference': request.form.get('third_preference'),
            'previous_ta_experience': request.form.get('previous_ta_experience'),
            'skills_qualifications': request.form.get('skills_qualifications'),
            'position_type': request.form.get('position_type'),
            'term_applying': request.form.get('term_applying'),
            'hours_per_week': request.form.get('hours_per_week'),
            'availability_data': request.form.get('availability_data'),
            'final_exam_availability': request.form.get('final_exam_availability'),
            'exam_period_details': request.form.get('exam_period_details'),
            'resides_in_kelowna': request.form.get('resides_in_kelowna'),
            'residence_status': request.form.get('residence_status'),
            'full_time_student': request.form.get('full_time_student'),
            'other_positions': request.form.get('other_positions'),
            'other_positions_description': request.form.get('other_positions_description')
        }

        # Handle file upload
        if 'transcript_upload' in request.files:
            file = request.files['transcript_upload']
            if file and file.filename:
                # Save file name for display
                profile_data['transcript_filename'] = file.filename
                # TODO: Implement actual file upload handling

        # Store in session for now (you might want to save to database instead)
        session['student_profile'] = profile_data
        
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('students.candidate_home'))
    
    # GET request handling
    

    # Get existing profile data (from session or database)
    profile = session.get('student_profile', {})
    
    # If profile exists but doesn't match current user, clear it
    if profile and profile.get('email') and profile.get('email') != current_user.email:
        session.pop('student_profile', None)
        profile = {}
    
    # Determine if this is editing an existing profile
    is_editing = bool(profile and (profile.get('student_number') or profile.get('name')))
    
    # Always show sidebar for consistency with the rest of the app
    hide_sidebar = False
    
    return render_template('student/build_profile.html', 
                         user=current_user, 
                         profile=profile,
                         is_editing=is_editing,
                         hide_sidebar=hide_sidebar)


@students_bp.route('/submit-profile', methods=['POST'])
def submit_profile():
    """Handle profile form submission"""
    # Validate required fields
    required_fields = ['name', 'email', 'student_number', 'program', 'year_of_study', 
                      'degree', 'faculty', 'first_preference', 'second_preference', 
                      'third_preference', 'position_type', 'term_applying', 
                      'hours_per_week', 'resides_in_kelowna', 'residence_status', 
                      'full_time_student']
    
    for field in required_fields:
        if not request.form.get(field):
            return f"{field.replace('_', ' ').title()} is required", 400

    # Validate email format
    email = request.form.get('email')
    if '@' not in email or '.' not in email:
        return "Invalid email format", 400

    # Validate course preferences are unique
    preferences = [
        request.form.get('first_preference'),
        request.form.get('second_preference'),
        request.form.get('third_preference')
    ]
    if len(set(preferences)) != len(preferences):
        return "Course preferences must be unique", 400

    # Get or create student profile
    profile = StudentProfile.query.filter_by(user_id=current_user.id).first()
    if not profile:
        profile = StudentProfile(user_id=current_user.id)
        db.session.add(profile)

    # Update profile data
    profile.ta_experience = {
        'previous_courses': [c.strip() for c in request.form.get('previous_ta_experience', '').split(',') if c.strip()],
        'position_type': request.form.get('position_type'),
        'term': request.form.get('term_applying'),
        'hours_per_week': int(request.form.get('hours_per_week'))
    }

    profile.skill = {
        'programming': [s.strip() for s in request.form.get('skills_qualifications', '').split(',') if s.strip()]
    }

    profile.course_pref = {
        'first': request.form.get('first_preference'),
        'second': request.form.get('second_preference'),
        'third': request.form.get('third_preference')
    }

    profile.application_info = {
        'resides_in_kelowna': request.form.get('resides_in_kelowna') == 'yes',
        'residence_status': request.form.get('residence_status'),
        'full_time_student': request.form.get('full_time_student') == 'yes',
        'other_positions': request.form.get('other_positions') == 'yes',
        'other_positions_details': request.form.get('other_positions_description', '')
    }

    # Handle profile picture
    if 'profile_picture' in request.files:
        file = request.files['profile_picture']
        if file:
            current_user.profile_picture_data = file.read()

    # Handle availability data
    if 'availability_data' in request.form:
        try:
            availability_data = json.loads(request.form['availability_data'])
            profile.availability = availability_data
        except json.JSONDecodeError:
            return "Invalid availability data format", 400

    # Save changes
    db.session.commit()

    flash('Profile saved successfully', 'success')
    return redirect(url_for('students.build_profile'))


@students_bp.route('/withdraw/<int:application_id>', methods=['POST'])
def withdraw_application(application_id):
    application = TAApplication.query.get_or_404(application_id)

    assigned = TAAssignment.query.filter_by(student_id=application.student_id, course_id=application.course_id).first()
    if assigned:
        abort(403)

    sid = application.student_id
    course = Course.query.get(application.course_id)

    db.session.delete(application)
    db.session.commit()

    notify_user(sid, f"You withdrew your application for {course.course_code}.",
                url_for('students.view_position', course_id=course.id))

    return redirect(url_for('students.candidate_home'))


@students_bp.route('/withdraw_offer/<int:course_id>', methods=['POST'])
def withdraw_offer(course_id):
    assignment = TAAssignment.query.filter_by(student_id=current_user.id, course_id=course_id).first()
    if assignment:
        assignment.status = 'Withdrawn'
        assignment.is_active = False
        db.session.commit()

        course = Course.query.get(course_id)
        notify_user(current_user.id, f"You withdrew your offer/assignment for {course.course_code}.",
                    url_for('students.candidate_home'))
    return redirect(url_for('students.candidate_home'))

@students_bp.route('/accept_offer/<int:course_id>', methods=['POST'])
def accept_offer(course_id):
    assignment = TAAssignment.query.filter_by(student_id=current_user.id, course_id=course_id).first()
    if assignment:
        assignment.status = 'Accepted'
        db.session.commit()

        course = Course.query.get(course_id)
        notify_user(current_user.id, f"Offer accepted for {course.course_code}.",
                    url_for('students.candidate_home'))
    return redirect(url_for('students.candidate_home'))


@students_bp.route('/decline_offer/<int:course_id>', methods=['POST'])
def decline_offer(course_id):
    student_id = current_user.id

    assignment = TAAssignment.query.filter_by(student_id=student_id, course_id=course_id).first()
    application = TAApplication.query.filter_by(student_id=student_id, course_id=course_id).first()

    if assignment:
        assignment.status = 'Declined'
    if application:
        application.status = ApplicationStatus.Rejected

    db.session.commit()

    course = Course.query.get(course_id)
    notify_user(student_id, f"You declined the offer for {course.course_code}.",
                url_for('students.candidate_home'))
    return redirect(url_for('students.candidate_home'))

@students_bp.route('/availability', methods=['GET', 'POST'])
def availability():
    user_id = current_user.id

    if request.method == 'POST':
        selected = request.form.getlist('availability')

        # Delete existing slots
        StudentAvailability.query.filter_by(user_id=user_id).delete()

        for entry in selected:
            try:
                day_str, time_str = entry.split('_')
                start_t = datetime.strptime(time_str, "%H:%M").time()                     # proper Python time
                end_t   = (datetime.combine(date.today(), start_t) + timedelta(hours=1)).time()

                new_slot = StudentAvailability(
                    user_id=user_id,
                    day_of_week=DayOfWeek[day_str],   # enum member, not raw string
                    start_time=start_t,
                    end_time=end_t
                )
                db.session.add(new_slot)
            except ValueError:
                flash('Invalid time format', 'error')
                return redirect(url_for('students.availability'))

        db.session.commit()

        notify_user(user_id, "Your availability has been updated.",
                    url_for('students.availability'))
        return redirect(url_for('students.availability'))

    # For GET requests, we don't need the selected variable
    # Get existing availability
    existing = StudentAvailability.query.filter_by(user_id=user_id).all()
    saved_slots = [f"{entry.day_of_week.name}_{entry.start_time.strftime('%H:%M')}" for entry in existing]

    # Check if user is a graduate student (Master's or PhD)
    student_profile = StudentProfile.query.filter_by(user_id=current_user.id).first()
    is_graduate = False
    if student_profile and student_profile.application_info:
        degree = student_profile.application_info.get('degree')
        is_graduate = degree in ['Master', 'PhD']
    
    # Get exam assignments for graduate students
    exam_assignments = []
    if is_graduate:
        assignments = TAAssignment.query.filter_by(
            student_id=user_id,
            is_active=True,
            status=AssignmentStatus.Accepted
        ).all()
        
        for assignment in assignments:
            # Get course schedule
            course_schedules = CourseSchedule.query.filter_by(course_id=assignment.course_id).all()
            for schedule in course_schedules:
                exam_assignments.append({
                    'title': f'TA Assignment for {assignment.course.course_code}',
                    'course_code': assignment.course.course_code,
                    'type': 'Lab' if assignment.lab_section else 'Marking',
                    'day_of_week': schedule.day_of_week.name,
                    'start_time': schedule.start_time.strftime('%H:%M'),
                    'end_time': schedule.end_time.strftime('%H:%M'),
                    'location': assignment.lab_section or 'TBD',
                    'start_hour': schedule.start_time.hour
                })
            
            # Get lab schedules if assigned to a lab section
            if assignment.lab_section:
                lab_schedules = LabSchedule.query.filter_by(
                    course_id=assignment.course_id,
                    section=assignment.lab_section
                ).all()
                
                for schedule in lab_schedules:
                    exam_assignments.append({
                        'title': f'Lab Section {assignment.lab_section}',
                        'course_code': assignment.course.course_code,
                        'type': 'Lab',
                        'day_of_week': schedule.day_of_week.name,
                        'start_time': schedule.start_time.strftime('%H:%M'),
                        'end_time': schedule.end_time.strftime('%H:%M'),
                        'location': assignment.lab_section,
                        'start_hour': schedule.start_time.hour
                    })

    return render_template('student/timetable.html', 
                         saved_slots=saved_slots,
                         exam_assignments=exam_assignments,
                         is_graduate=is_graduate)





@students_bp.route('/name/<string:name>')
def get_student_by_name(name):
    return render_template('student_dashboard.html', name=name)

@students_bp.route('/id/<int:id>')
def get_student_by_id(id):
    return render_template('student_dashboard.html', id=id)

@students_bp.route('/name/<string:name>/id/<int:id>')
def get_student_by_name_and_id(name, id):
    return render_template('student_dashboard.html', name=name, id=id)

@students_bp.route('/')
def index():
    return render_template('student_dashboard.html')

@students_bp.route('/accept-offer/<int:assignment_id>', methods=['POST'])
def accept_lab_offer(assignment_id):
    assignment = TAAssignment.query.get_or_404(assignment_id)
    assignment.status = AssignmentStatus.Accepted
    db.session.commit()
    return redirect(url_for('students.view_position', course_id=assignment.course_id))


@students_bp.route('/decline-offer/<int:assignment_id>', methods=['POST'])
def decline_lab_offer(assignment_id):
    assignment = TAAssignment.query.get_or_404(assignment_id)
    assignment.status = AssignmentStatus.Declined
    assignment.assigned_day = None
    assignment.assigned_hour = None
    db.session.commit()
    return redirect(url_for('students.view_position', course_id=assignment.course_id))
