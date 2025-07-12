from flask import Blueprint, redirect, render_template, request, url_for, abort, session
from flask_login import login_required, current_user
from flask_security import auth_required, current_user
from app.models import ApplicationStatus, AssignmentStatus, Course, DayOfWeek, LabSchedule, StudentAvailability, TAApplication, TAAssignment, User, TARequest, InstructorRequestResponse, InstructorRequestQuestion
from app.extensions import db
from sqlalchemy.orm import aliased
from datetime import datetime, timedelta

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
        .filter(Course.is_active == True)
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

    return render_template('student_dashboard.html', courses=course_data)

@students_bp.route('/apply/<int:course_id>', methods=['POST'])
def apply_to_course(course_id):

    # THIS IS TEMPORARY AND NEEDS RBA
    student_id = 1  # TODO TEMPORARY
    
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

    return redirect(url_for('students.student_dashboard'))

@students_bp.route('/position/<int:course_id>')
def view_position(course_id):
    student_id = 1  # TODO TEMPORARY
    course = (
        db.session.query(Course, User)
        .join(User, Course.instructor_id == User.id)
        .filter(Course.id == course_id)
        .filter(Course.id == course_id, Course.is_active == True)
        .first()
    )

    if not course:
        return "Course not found", 404

    course_obj, instructor = course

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
    student_id = 1  ## TODO TEMPORARY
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
    assignment = TAAssignment.query.filter_by(student_id=1, course_id=course_id).first()
    if assignment:
        assignment.status = 'Withdrawn'
        assignment.is_active = False
        db.session.commit()
    return redirect(url_for('students.candidate_home'))

@students_bp.route('/accept_offer/<int:course_id>', methods=['POST'])
def accept_offer(course_id):
    assignment = TAAssignment.query.filter_by(student_id=1, course_id=course_id).first()
    if assignment:
        assignment.status = 'Accepted'
        db.session.commit()
    return redirect(url_for('students.candidate_home'))


@students_bp.route('/decline_offer/<int:course_id>', methods=['POST'])
def decline_offer(course_id):
    student_id = 1  # TODO TEMPORARY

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
    user_id = 1  # TODO TEMPORARY 

    if request.method == 'POST':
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

    return render_template('student/timetable.html', saved_slots=saved_slots)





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