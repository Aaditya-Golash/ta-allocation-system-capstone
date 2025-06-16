from flask import Blueprint, render_template, request
from app.models import RoleEnum, User

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/')
def index():
    fake_users = [
        {
            'id': 1,
            'firstname': 'Jane',
            'lastname': 'Doe',
            'email': 'jane.doe@example.com',
            'role': RoleEnum.admin
        }
    ]
    return render_template('admin.html', users=fake_users)

@admin_bp.route('/name/<string:name>')
def get_student_by_name(name):
    return render_template('admin.html', name=name)

@admin_bp.route('/create')
def create_user():
    return "Create User Page (coming soon)"

@admin_bp.route('/delete/<int:user_id>', methods=['POST'])
def delete_user(user_id):
    return f"Delete for user {user_id}"

@admin_bp.route('/user/<int:user_id>')
def view_user(user_id):
    user = User.query.get(user_id)
    return render_template('profile.html', user=user, editable=False)

@admin_bp.route('/user/<int:user_id>/edit', methods=['GET', 'POST'])
def edit_user(user_id):
    user = User.query.get(user_id)
    if request.method == 'POST':
        pass
    return render_template('profile.html', user=user, editable=True)

