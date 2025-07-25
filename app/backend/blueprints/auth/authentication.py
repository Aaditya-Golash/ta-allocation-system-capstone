from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_security import current_user, login_required, login_user, logout_user
from flask_security.utils import hash_password

from app.backend.forms.signup_form import ExtendedRegisterForm
from app.backend.blueprints.auth.services import post_register_handler

# audit‐log helper and enum
from app.backend.blueprints.admin.services import log_action, ActionType

from app.extensions import security, db
from app import PACIFIC
from app.backend.blueprints.admin.admin import log_action
from app.models import ActionType
from app.extensions import security
from datetime import datetime
from zoneinfo import ZoneInfo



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
            # create user
            datastore = security.datastore
            hashed_password = hash_password(form.password.data)
             # This creates the user object IN MEMORY and adds it to the session.
             # It does NOT commit to the database yet.
           
            user = datastore.create_user(
                email            = form.email.data,
                password         = hashed_password,
                firstname        = form.firstname.data,
                lastname         = form.lastname.data,
                student_number   = form.student_number.data,
                student_program  = form.student_program.data,
                student_year     = form.student_year.data
            )

            # any extra hooks (e.g. default roles)
            post_register_handler(form, user)

            # commit to get an ID
            db.session.commit()
            db.session.refresh(user)

            # log the registration event
            log_action(

                user_id,
                datetime.now(PACIFIC),

                ActionType.NEW_USER,
                f'User "ID{user.id}: {user.firstname} {user.lastname}" registered.'
            )

            # auto‐login and redirect
            login_user(user)
            session.pop('student_profile', None)

            if user.has_role('student'):
                session['new_user_signup'] = True
                return redirect(url_for('students.build_profile'))
            else:
                flash("Registration successful!", "success")
                return redirect(url_for('auth.post_login_router'))

        except Exception as e:
            db.session.rollback()
            msg = str(e).lower()

            # Debug prints (from feature-build-profile)
            print(f"REGISTER VIEW: An exception was caught from the handler: {e}")
            print(f"\n--- FORM VALIDATION FAILED WITH ERRORS: {form.errors} ---\n")

            if 'email' in msg:
                flash("That email is already registered.", "error")
            elif 'student_number' in msg:
                flash("That student number is already registered.", "error")
            else:
                flash(f"Registration failed: {e}", "error")



    elif request.method == 'POST':
        # validation errors
        print(f"REGISTER VALIDATION ERRORS: {form.errors}")

    return render_template(
        'security/custom_signup.html',
        register_user_form=form
    )


# ==============================
# POST-LOGIN ROUTER
# ==============================
@auth_bp.route('/post-login-router')
@login_required
def post_login_router():
    # log the login event
    log_action(
        current_user.id,
        datetime.now(PACIFIC),
        ActionType.LOGIN,
        f'User "ID{current_user.id}: {current_user.firstname} {current_user.lastname}" logged in.'
    )

    if current_user.has_role('admin'):
        return redirect(url_for('admin.admin_dashboard'))
    if current_user.has_role('scheduler'):
        return redirect(url_for('ta_coordinator.dashboard'))
    if current_user.has_role('instructor'):
        return redirect(url_for('instructors.dashboard'))
    if current_user.has_role('student'):
        # if brand-new student, force build-profile
        is_new  = session.pop('new_user_signup', False)
        profile = session.get('student_profile')
        if is_new and (not profile or profile.get('email') != current_user.email):
            session.pop('student_profile', None)
            return redirect(url_for('students.build_profile'))
        return redirect(url_for('students.candidate_home'))

    return redirect(url_for('auth.index'))


# ==============================
# LOGOUT
# ==============================
@auth_bp.route('/logout')
@login_required
def logout():
    session.clear()
    logout_user()
    return redirect(url_for('security.login'))
