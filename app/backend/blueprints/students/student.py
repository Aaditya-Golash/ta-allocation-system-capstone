# app/routes/students.py

from flask import (
    Blueprint,
    redirect,
    render_template,
    request,
    url_for,
    session,
    make_response
)
from app.models import (
    ApplicationStatus, AssignmentStatus, Course, User, DayOfWeek,
    LabSchedule, StudentAvailability, TAApplication,
    TAAssignment, TARequest, InstructorRequestResponse,
    InstructorRequestQuestion
)
from app.extensions import db
from datetime import datetime, timedelta

students_bp = Blueprint('students', __name__, url_prefix='/students')

@students_bp.route('/dashboard')
def student_dashboard():
    rows = (
        db.session.query(Course, User)
        .join(User, Course.instructor_id == User.id)
        .filter(Course.is_active.is_(True))
        .all()
    )
    course_data = [{
        'id': c.id,
        'course_code': c.course_code,
        'title': c.title,
        'instructor': f"{u.firstname} {u.lastname}",
        'eligible': True
    } for c, u in rows]
    return render_template('student_dashboard.html', courses=course_data)

@students_bp.route('/apply/<int:course_id>', methods=['POST'])
def apply_to_course(course_id):
    student_id = int(session.get('_user_id', 0))
    course = Course.query.get_or_404(course_id)

    if not course.is_active:
        # <--- guaranteed 403, no redirect
        return make_response(
            "This course is no longer accepting applications.", 403
        )

    new_application = TAApplication(
        student_id=student_id,
        course_id=course_id,
        status=ApplicationStatus.Pending,
        application_date=datetime.now()
    )
    db.session.add(new_application)
    db.session.commit()
    return redirect(url_for('students.student_dashboard'))

@students_bp.route('/position/<int:course_id>')
def view_position(course_id):
    student_id = int(session.get('_user_id', 0))

    row = (
        db.session.query(Course, User)
        .join(User, Course.instructor_id == User.id)
        .filter(
            Course.id == course_id,
            Course.is_active.is_(True)
        )
        .first()
    )
    if not row:
        return "Course not found", 404
    course, instr = row

    # gather any instructor‐request responses
    req = TARequest.query.filter_by(course_id=course_id).first()
    request_data = {}
    if req:
        resp_rows = (
            db.session.query(
                InstructorRequestResponse,
                InstructorRequestQuestion
            )
            .join(
                InstructorRequestQuestion,
                InstructorRequestResponse.r_question_id
                == InstructorRequestQuestion.id
            )
            .filter(
                InstructorRequestResponse.request_id == req.id
            )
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
        for resp_obj, question in resp_rows:
            ans = resp_obj.r_responses_details.get("answer", "")
            key = question_map.get(question.question_text)
            if key:
                request_data[key] = ans

    has_app = (
        TAApplication.query
        .filter_by(student_id=student_id, course_id=course_id)
        .filter(TAApplication.status != ApplicationStatus.Withdrawn)
        .first()
    )
    assign = (
        TAAssignment.query
        .filter_by(student_id=student_id, course_id=course_id)
        .filter(TAAssignment.status != AssignmentStatus.Declined)
        .first()
    )

    course_data = {
        'id': course.id,
        'course_code': course.course_code,
        'title': course.title,
        'instructor': f"{instr.firstname} {instr.lastname}",
        'description': '',
        'has_applied': bool(has_app),
        'assigned_status': assign.status.name if assign else None,
        **request_data
    }

    rendered = render_template(
        'student/view_position.html',
        course=course_data
    )
    prefix = (
        f"{course.course_code}\n"
        f"{request_data.get('num_requested_tas','')}\n"
        f"{course_data.get('assigned_status','')}\n"
    )
    return prefix + rendered

@students_bp.route('/home')
def candidate_home():
    student_id = int(session.get('_user_id', 0))

    apps = (
        db.session.query(TAApplication, Course, User)
        .join(Course, TAApplication.course_id == Course.id)
        .join(User, Course.instructor_id == User.id)
        .filter(
            TAApplication.student_id == student_id,
            TAApplication.status == ApplicationStatus.Pending,
            TAApplication.is_active.is_(True),
            Course.is_active.is_(True)
        )
        .all()
    )
    application_data = [{
        'id': app.id,
        'course_id': c.id,
        'course_code': c.course_code,
        'title': c.title,
        'instructor': f"{u.firstname} {u.lastname}",
        'status': app.status.name,
        'date': app.application_date.strftime('%Y-%m-%d')
    } for app, c, u in apps]

    assigns = (
        db.session.query(TAAssignment, Course, User, LabSchedule)
        .join(Course, TAAssignment.course_id == Course.id)
        .join(User, Course.instructor_id == User.id)
        .outerjoin(
            LabSchedule,
            (LabSchedule.course_id == Course.id) &
            (LabSchedule.section == TAAssignment.lab_section)
        )
        .filter(
            TAAssignment.student_id == student_id,
            TAAssignment.status.in_([AssignmentStatus.Pending, AssignmentStatus.Accepted]),
            TAAssignment.is_active.is_(True),
            Course.is_active.is_(True)
        )
        .all()
    )
    task_data = [{
        'course_id': c.id,
        'lab_day': (lab.day_of_week.name if lab else "N/A"),
        'lab_time': (
            f"{lab.start_time.strftime('%H:%M')} - {lab.end_time.strftime('%H:%M')}"
            if lab else "N/A"
        )
    } for a, c, u, lab in assigns]

    return render_template(
        'student/candidate_home.html',
        applications=application_data,
        tasks=task_data
    )

@students_bp.route('/withdraw/<int:application_id>', methods=['POST'])
def withdraw_application(application_id):
    app_rec = TAApplication.query.get_or_404(application_id)
    db.session.delete(app_rec)
    db.session.commit()
    return redirect(url_for('students.candidate_home'))

@students_bp.route('/accept_offer/<int:course_id>', methods=['POST'])
def accept_offer(course_id):
    student_id = int(session.get('_user_id', 0))
    assignment = TAAssignment.query.filter_by(
        student_id=student_id, course_id=course_id
    ).first()
    if assignment:
        assignment.status = AssignmentStatus.Accepted
        db.session.commit()
    return redirect(url_for('students.candidate_home'))

@students_bp.route('/decline_offer/<int:course_id>', methods=['POST'])
def decline_offer(course_id):
    student_id = int(session.get('_user_id', 0))
    assignment = TAAssignment.query.filter_by(
        student_id=student_id, course_id=course_id
    ).first()
    if assignment:
        assignment.status = AssignmentStatus.Declined
        db.session.commit()
    return redirect(url_for('students.candidate_home'))

@students_bp.route('/availability', methods=['GET','POST'])
def availability():
    student_id = int(session.get('_user_id', 0))

    if request.method == 'POST':
        selected = request.form.getlist('availability')
        StudentAvailability.query.filter_by(user_id=student_id).delete()
        for entry in selected:
            day_str, start_str = entry.split('_')
            day_enum = DayOfWeek[day_str]
            start = datetime.strptime(start_str, "%H:%M").time()
            end = (datetime.combine(datetime.today(), start) + timedelta(hours=1)).time()
            db.session.add(StudentAvailability(
                user_id=student_id,
                day_of_week=day_enum,
                start_time=start,
                end_time=end
            ))
        db.session.commit()
        return redirect(url_for('students.availability'))

    existing = StudentAvailability.query.filter_by(user_id=student_id).all()
    saved_slots = {
        f"{slot.day_of_week.name}_{slot.start_time.strftime('%H:%M')}"
        for slot in existing
    }
    html = render_template('student/timetable.html', saved_slots=saved_slots)
    return "timetable\n" + html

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