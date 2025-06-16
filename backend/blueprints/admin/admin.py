from flask import Blueprint, render_template
from app.models import RoleEnum

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/')
def index():
    fake_users = [
        {
            'id': 1,
            'name': 'Jane Doe',
            'email': 'jane.doe@example.com',
            'role': RoleEnum.admin
        },
        {
            'id': 2,
            'name': 'John Smith',
            'email': 'john.smith@ubc.ca',
            'role': RoleEnum.student
        }
    ]
    return render_template('admin.html', users=fake_users)

@admin_bp.route('/name/<string:name>')
def get_student_by_name(name):
    return render_template('admin.html', name=name)

@admin_bp.route('/create')
def create_user():
    return "Create User Page (coming soon)"


@admin_bp.route('/edit/<int:user_id>')
def edit_user(user_id):
    return f"Edit page for user {user_id} (not implemented yet)"

@admin_bp.route('/delete/<int:user_id>', methods=['POST'])
def delete_user(user_id):
    return f"Delete for user {user_id}"
