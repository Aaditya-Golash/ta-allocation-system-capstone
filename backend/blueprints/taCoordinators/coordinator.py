from flask import Blueprint, render_template

ta_coordinators_bp = Blueprint('coordinators', __name__)



@ta_coordinators_bp.route('/coordinator')
def index():
    return render_template('taCoordinator.html')



@ta_coordinators_bp.route('/name/<string:name>')
def get_student_by_name(name):
    return render_template('taCoordinator.html', name=name)
