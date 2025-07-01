from flask import Blueprint, render_template, request

instructors_bp = Blueprint('instructors', __name__,url_prefix='/instructors')
@instructors_bp.route('/')
def index():
    return render_template('instructor_dashboard.html')

@instructors_bp.route('/requests', methods=['GET', 'POST'])
def instructor_requests():
    return render_template('instructor_requests.html')

@instructors_bp.route('/name/<string:name>')
def get_student_by_name(name):
    return render_template('instructor_dashboard.html', name=name)

@instructors_bp.route('/name/<string:course_name>')
def get_student_by_id(course_name):
    return render_template('instructor_dashboard.html', course_name=course_name)

@instructors_bp.route('/name/<string:name>/id/<int:id>')
def get_student_by_name_and_id(name, course_name):
    return render_template('instructor_dashboard.html', name=name, course_name=course_name)  