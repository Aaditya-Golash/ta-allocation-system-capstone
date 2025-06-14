from flask import Blueprint, render_template

taCoordinator_bp = Blueprint('coordinators', __name__, template_folder='../templates')

@taCoordinator_bp.route('/')
def index():
    return render_template('taCoordinator.html')

@taCoordinator_bp.route('/name/<string:name>')
def get_student_by_name(name):
    return render_template('taCoordinator.html', name=name)

