from flask import Blueprint, render_template, request, redirect, flash
from app.models import User
from backend.blueprints.admin.services import (
    get_users,
    remove_user,
    edit_user_profile,
)
from .forms import CreateUserForm
from .services import create_new_user, UserCreationError
from app.extensions import db


admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


@admin_bp.route('/')
def index():
    users = get_users()

    return render_template('admin.html', users=users)


@admin_bp.route('/name/<string:name>')
def get_student_by_name(name):
    return render_template('admin.html', name=name)


@admin_bp.route('/create', methods=['GET', 'POST'])
def create_user():
    form = CreateUserForm()

    if form.validate_on_submit():
        try:
            new_user = create_new_user(
                firstname=form.firstname.data,
                lastname=form.lastname.data,
                email=form.email.data,
                password=form.password.data,
                role=form.role.data
            )

            flash(
                f"User '{new_user.firstname} {new_user.lastname}' "
                "created successfully.",
                "success"
            )            
            return redirect('/admin')       
        except UserCreationError as e:
            flash(str(e), "danger")
            pass

    return render_template('createuser.html', form=form)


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
