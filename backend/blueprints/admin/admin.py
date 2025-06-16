from flask import Blueprint, render_template

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/')
def index():
    return render_template('admin.html')

@admin_bp.route('/name/<string:name>')
def get_student_by_name(name):
    return render_template('admin.html', name=name)

@admin_bp.route('/create')
def create_user():
    return "Create User Page (coming soon)"


