from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_security import current_user, login_required, login_user
from flask_security.utils import hash_password

from app.backend.forms.signup_form import ExtendedRegisterForm
from app.backend.blueprints.auth.services import post_register_handler
from app.backend.blueprints.admin.admin import log_action
from app.models import ActionType
from app.extensions import security
from datetime import datetime
from zoneinfo import ZoneInfo

PACIFIC = ZoneInfo("America/Vancouver")

auth_bp = Blueprint('auth', __name__)

# Home Page
@auth_bp.route('/')
def index():
    return render_template('index.html')
# ==============================
# SIGNUP
# ==============================

@auth_bp.route('/signup', methods=['GET', 'POST'])
def user_register():
    form = ExtendedRegisterForm()

    if form.validate_on_submit():
        try:
            datastore = security.datastore

            hashed_password = hash_password(form.password.data)
             # This creates the user object IN MEMORY and adds it to the session.
             # It does NOT commit to the database yet.
           
            user = datastore.create_user(
                email=form.email.data,
                password=hashed_password, 
                firstname=form.firstname.data,
                lastname=form.lastname.data,
                student_number=form.student_number.data,
                student_program=form.student_program.data,
                student_year=form.student_year.data
            )
            
            user_id = post_register_handler(form, user)

            flash("Registration successful! Please build your profile.", "success")
            log_action(
                user_id,
                datetime.now(PACIFIC),
                ActionType.NEW_USER,
                f"User \"ID{user.id}: {user.firstname} {user.lastname}\" was registered."
            )
            # Auto-login the user and redirect to build profile
            login_user(user)
            return redirect(url_for('students.build_profile'))

        except Exception as e:
            # The handler already rolled back, but we catch the exception
            # to prevent a server crash and show an error message.
            print(f"REGISTER VIEW: An exception was caught from the handler: {e}")
            print(f"\n--- FORM VALIDATION FAILED WITH ERRORS: {form.errors} ---\n")
            flash("An error occurred during registration. Please try again.", "error")
            # Fall through to re-render the form

    elif request.method == 'POST':
        print(f"\nFORM VALIDATION FAILED WITH ERRORS: {form.errors}\n")

    return render_template(
        'security/custom_signup.html',
        register_user_form=form
    )
# ==============================
# LOGIN
# ==============================

# this function is responsible for routing users to the correct page after they sign in.


# if someone has multiple roles, it will route them from the highest privilege role they have.
# these privileges, in order, are admin, coordinator, instructor, student

@auth_bp.route('/post-login-router')
@login_required
def post_login_router():
    log_action(
        current_user.id,
        datetime.now(PACIFIC),
        ActionType.LOGIN,
        f"User \"ID{current_user.id}: {current_user.firstname} {current_user.lastname}\" logged in."
    )
    if current_user.has_role('admin'):
        return redirect(url_for('admin.admin_dashboard'))
    if current_user.has_role('scheduler'):
        return redirect(url_for('ta_coordinator.dashboard'))
    if current_user.has_role('instructor'):
        return redirect(url_for('instructors.dashboard'))
    if current_user.has_role('student'):
        return redirect(url_for('students.student_dashboard'))
    return redirect('/')
