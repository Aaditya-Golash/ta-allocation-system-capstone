from flask import Blueprint, render_template, request, redirect
from app.models import RoleEnum, User
from backend.blueprints.admin.services import get_users, remove_user, edit_user_profile
from app.extensions import db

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
        }, 
        {
            'id': 2,
            'firstname': 'John',
            'lastname': 'Doe',
            'email': 'john.doe@example.com',
            'role': RoleEnum.student
        }, 
    ]

    users = get_users()


    return render_template('admin.html', users=users)
    #return render_template('admin.html', users=fake_users)

@admin_bp.route('/name/<string:name>')
def get_student_by_name(name):
    return render_template('admin.html', name=name)

@admin_bp.route('/create')
def create_user():
    return "Create User Page (coming soon)"

@admin_bp.route('/delete/<int:user_id>', methods=['POST'])
def delete_user(user_id):
    remove_user(user_id)
    return redirect('/admin')

@admin_bp.route('/user/<int:user_id>')
def view_user(user_id):
    user = db.session.get(User, user_id)
    return render_template('profile.html', user=user, editable=False)

@admin_bp.route('/user/<int:user_id>/edit', methods=['GET', 'POST'])
def edit_user(user_id):
    user = db.session.get(User, user_id)
    if request.method == 'POST':
        edit_user_profile(user_id, request.form)
        return redirect(f'/admin/user/{user_id}')
    return render_template('profile.html', user=user, editable=True)

