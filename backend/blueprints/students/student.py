from flask import Blueprint, redirect, render_template, url_for
from flask_login import login_required, current_user
from app.models import Course, User
from app.extensions import db

students_bp = Blueprint('students', __name__, url_prefix='/students')

@students_bp.route('/dashboard')
def student_dashboard():
    from app.models import Course, User
    from app.extensions import db

    courses = (
        db.session.query(Course, User)
        .join(User, Course.instructor_id == User.id)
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
    return render_template('student_dashboard.html')

@students_bp.route('/position/<int:course_id>')
def view_position(course_id):
    from app.models import Course, User
    from app.extensions import db

    course = (
        db.session.query(Course, User)
        .join(User, Course.instructor_id == User.id)
        .filter(Course.id == course_id)
        .first()
    )

    if not course:
        return "Course not found", 404

    course_obj, instructor = course

    course_data = {
        'course_code': course_obj.course_code,
        'title': course_obj.title,
        'instructor': f"{instructor.firstname} {instructor.lastname}",
        'description': 'This is where we can display TA duties, requirements, etc.'
    }

    return render_template('student/view_position.html', course=course_data)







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