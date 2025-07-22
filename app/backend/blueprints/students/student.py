from flask import Blueprint, redirect, render_template, request, url_for, abort, session, flash
from flask_login import login_required, current_user
from flask_security import auth_required, current_user
from app.models import ApplicationStatus, AssignmentStatus, Course, DayOfWeek, LabSchedule, StudentAvailability, TAApplication, TAAssignment, User, TARequest, InstructorRequestResponse, InstructorRequestQuestion, ExamAssignment, ExamAssignmentType
from app.extensions import db
from sqlalchemy.orm import aliased
from datetime import datetime, timedelta
import json

students_bp = Blueprint('students', __name__, url_prefix='/students')

@students_bp.before_request
def before_students_request():
    auth_required('session', 'token')

    if not current_user.has_role('student'):
        abort(403)
    else:
        session['current_role'] = 'student'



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
    db.session.commit()

    return redirect(url_for('students.candidate_home'))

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

    has_applied = (
        TAApplication.query
        .filter_by(student_id=student_id, course_id=course_id)
        .filter(TAApplication.status == ApplicationStatus.Pending)
        .first()
    )

    application = TAApplication.query.filter_by(student_id=student_id, course_id=course_id).first()

    assignment = (
        TAAssignment.query
        .filter_by(student_id=student_id, course_id=course_id)
        .filter(TAAssignment.status != AssignmentStatus.Declined)
        .first()
    )


    course_data = {
        'id': course_obj.id,
        'course_code': course_obj.course_code,
        'title': course_obj.title,
        'instructor': f"{instructor.firstname} {instructor.lastname}",
        'description': 'We can change this later if we put this in',
        'has_applied': has_applied is not None,
        'assigned_status': assignment.status.name if assignment else None,
        'application_status': application.status.name if application else None,
        **request_data  
    }

    return render_template('student/view_position.html', course=course_data)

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


@students_bp.route('/build-profile', methods=['GET', 'POST'])
def build_profile():
    """Handle build profile page - both display and form submission"""
    
    if request.method == 'POST':
        # Handle form submission
        try:
            # Get form data
            form_data = {
                'name': request.form.get('name'),
                'email': request.form.get('email'),
                'student_number': request.form.get('student_number'),
                'employee_id': request.form.get('employee_id'),
                'year_of_study': request.form.get('year_of_study'),
                'program': request.form.get('program'),
                'degree': request.form.get('degree'),
                'faculty': request.form.get('faculty'),
                'subject_preferences': request.form.getlist('subject_preferences'),
                'previous_ta_experience': request.form.get('previous_ta_experience'),
                'skills_qualifications': request.form.get('skills_qualifications'),
                'position_type': request.form.get('position_type'),
                'term_applying': request.form.get('term_applying'),
                'hours_per_week': request.form.get('hours_per_week'),
                'resides_in_kelowna': request.form.get('resides_in_kelowna'),
                'residence_status': request.form.get('residence_status'),
                'full_time_student': request.form.get('full_time_student'),
                'other_positions': request.form.get('other_positions'),
                'other_positions_description': request.form.get('other_positions_description')
            }
            
            # Store profile data in user session or database
            # For now, storing in session - you can modify to save to database
            session['student_profile'] = form_data
            
            # Clear the new user signup flag since they've completed their profile
            session.pop('new_user_signup', None)
            
            # Remove flash message to avoid clutter on login page
            return redirect(url_for('students.candidate_home'))
            
        except Exception as e:
            flash('Error saving profile. Please try again.', 'error')
            return redirect(url_for('students.build_profile'))
    
    # GET request - display form
    # Get existing profile data (from session or database)
    profile = session.get('student_profile', {})
    
    # If profile exists but doesn't match current user, clear it
    if profile and profile.get('email') and profile.get('email') != current_user.email:
        session.pop('student_profile', None)
        profile = {}
    
    # Determine if this is editing an existing profile
    is_editing = bool(profile and (profile.get('student_number') or profile.get('name')))
    
    # Only hide sidebar for new users building profile, not for editing
    hide_sidebar = not is_editing
    
    return render_template('student/build_profile.html', 
                         user=current_user, 
                         profile=profile,
                         is_editing=is_editing,
                         hide_sidebar=hide_sidebar)


@students_bp.route('/submit-profile', methods=['POST'])
def submit_profile():
    """Alternative endpoint for form submission if needed"""
    return redirect(url_for('students.build_profile'))


@students_bp.route('/withdraw/<int:application_id>', methods=['POST'])
def withdraw_application(application_id):
    application = TAApplication.query.get_or_404(application_id)

    assigned = TAAssignment.query.filter_by(student_id=application.student_id, course_id=application.course_id).first()
    if assigned:
        abort(403)

    db.session.delete(application)
    db.session.commit()
    return redirect(url_for('students.candidate_home'))


@students_bp.route('/withdraw_offer/<int:course_id>', methods=['POST'])
def withdraw_offer(course_id):
    assignment = TAAssignment.query.filter_by(student_id=current_user.id, course_id=course_id).first()
    if assignment:
        assignment.status = 'Withdrawn'
        assignment.is_active = False
        db.session.commit()
    return redirect(url_for('students.candidate_home'))

@students_bp.route('/accept_offer/<int:course_id>', methods=['POST'])
def accept_offer(course_id):
    assignment = TAAssignment.query.filter_by(student_id=current_user.id, course_id=course_id).first()
    if assignment:
        assignment.status = 'Accepted'
        db.session.commit()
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
    return redirect(url_for('students.candidate_home'))

@students_bp.route('/availability', methods=['GET', 'POST'])
def availability():
    user_id = current_user.id

    if request.method == 'POST':
        # Handle new calendar format
        availability_data = request.form.get('availability_data')
        if availability_data:
            try:
                selected_slots = json.loads(availability_data)
                
                # Clear existing availability
                StudentAvailability.query.filter_by(user_id=user_id).delete()
                
                # Add new availability slots
                for slot_key in selected_slots:
                    day, time = slot_key.split('_', 1)
                    # Convert time format from "8:00 AM" to "08:00"
                    time_obj = datetime.strptime(time, "%I:%M %p")
                    time_str = time_obj.strftime("%H:%M")
                    
                    new_slot = StudentAvailability(
                        user_id=user_id,
                        day_of_week=day.capitalize(), 
                        start_time=time_str,
                        end_time=(datetime.strptime(time_str, "%H:%M") + timedelta(hours=1)).time()
                    )
                    db.session.add(new_slot)
                
                db.session.commit()
                flash('Availability updated successfully!', 'success')
            except (json.JSONDecodeError, ValueError) as e:
                flash('Error processing availability data. Please try again.', 'error')
                print(f"Error processing availability data: {e}")
        else:
            # Fallback to old checkbox format
            selected = request.form.getlist('availability')
            StudentAvailability.query.filter_by(user_id=user_id).delete()

            for entry in selected:
                day, time = entry.split('_')
                new_slot = StudentAvailability(
                    user_id=user_id,
                    day_of_week=day, 
                    start_time=time,
                    end_time=(datetime.strptime(time, "%H:%M") + timedelta(hours=1)).time()
                )
                db.session.add(new_slot)

            db.session.commit()
        
        return redirect(url_for('students.availability'))
    
    existing = StudentAvailability.query.filter_by(user_id=user_id).all()
    saved_slots = {f"{entry.day_of_week.name}_{entry.start_time.strftime('%H:%M')}" for entry in existing}

    # Get exam assignments for the current student
    exam_assignments = (
        db.session.query(ExamAssignment, Course)
        .join(Course, ExamAssignment.course_id == Course.id)
        .filter(ExamAssignment.student_id == user_id)
        .filter(ExamAssignment.is_active == True)
        .all()
    )

    exam_data = []
    for exam, course in exam_assignments:
        # Format date and time for display
        date_str = exam.date.strftime('%B %d, %Y') if exam.date else 'TBD'
        start_time_str = exam.start_time.strftime('%I:%M %p') if exam.start_time else 'TBD'
        end_time_str = exam.end_time.strftime('%I:%M %p') if exam.end_time else 'TBD'
        
        # Get day of week from date
        day_of_week = exam.date.strftime('%A') if exam.date else 'Unknown'
        
        # Convert time to 12-hour format for comparison
        start_hour = exam.start_time.hour if exam.start_time else 0
        start_minute = exam.start_time.minute if exam.start_time else 0
        
        exam_data.append({
            'id': exam.id,
            'title': exam.title,
            'description': exam.description,
            'type': exam.assignment_type.value,
            'date': date_str,
            'day_of_week': day_of_week,
            'start_time': start_time_str,
            'end_time': end_time_str,
            'start_hour': start_hour,
            'start_minute': start_minute,
            'location': exam.location,
            'course_code': course.course_code,
            'course_title': course.title
        })

    # Convert saved_slots set to a dictionary for JSON serialization
    saved_slots_dict = {slot: True for slot in saved_slots}

    return render_template('student/timetable.html', saved_slots=saved_slots_dict, exam_assignments=exam_data)





@students_bp.route('/name/<string:name>')
def get_student_by_name(name):
    return redirect(url_for('students.candidate_home'))

@students_bp.route('/id/<int:id>')
def get_student_by_id(id):
    return redirect(url_for('students.candidate_home'))

@students_bp.route('/name/<string:name>/id/<int:id>')
def get_student_by_name_and_id(name, id):
    return redirect(url_for('students.candidate_home'))

@students_bp.route('/')
def index():
    return redirect(url_for('students.candidate_home'))