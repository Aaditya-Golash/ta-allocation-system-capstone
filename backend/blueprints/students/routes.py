from flask import Blueprint, render_template

students_bp = Blueprint('students', __name__, template_folder='../templates')
@students_bp.route('/')
def index():
    return render_template('student.html')

@students_bp.route('/name/<string:name>')
def get_student_by_name(name):
    return render_template('student.html', name=name)

@students_bp.route('/id/<int:id>')
def get_student_by_id(id):
    return render_template('student.html', id=id)

@students_bp.route('/name/<string:name>/id/<int:id>')
def get_student_by_name_and_id(name, id):
    return render_template('student.html', name=name, id=id)