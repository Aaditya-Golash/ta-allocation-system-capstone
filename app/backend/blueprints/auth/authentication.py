from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_security import current_user, login_required
from flask_security.utils import hash_password, verify_password
from flask_login import login_user, logout_user, login_required as flask_login_required
from functools import wraps

from app.backend.forms.signup_form import ExtendedRegisterForm
from app.backend.forms.login_form import ExtendedLoginForm
from app.backend.blueprints.auth.services import post_register_handler
from app.backend.blueprints.admin.admin import log_action
from app.models import ActionType, User
from app.extensions import security, db
from datetime import datetime
from zoneinfo import ZoneInfo

PACIFIC = ZoneInfo("America/Vancouver")

auth_bp = Blueprint('auth', __name__)

def anonymous_user_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if current_user.is_authenticated:
            return redirect(url_for('auth.post_login_router'))
        return f(*args, **kwargs)
    return decorated_function

# Home Page
@auth_bp.route('/')
def index():
    return render_template('index.html')

# ==============================
# LOGIN
# ==============================

@auth_bp.route('/login', methods=['GET', 'POST'])
@anonymous_user_required
def login():
    # Return 200 for form renders, 302 for redirects
    form = ExtendedLoginForm()

    if request.method == 'POST':
        # First validate the form data
        if not form.validate():
            flash("Invalid email or password", "error")
            return render_template('security/custom_login.html', 
                                login_user_form=form,
                                error_cls="bg-red-50 text-red-700"), 200

        # Get the stripped values from the form
        email = form.email.data.strip() if form.email.data else ""
        password = form.password.data.strip() if form.password.data else ""

        # Find the user
        user = User.query.filter_by(email=email).first()
        if not user:
            flash("Invalid email or password", "error")
            form.password.errors.append("Invalid email or password")
            return render_template('security/custom_login.html', 
                                login_user_form=form,
                                error_cls="bg-red-50 text-red-700"), 200

        # Check password
        if not verify_password(password, user.password):
            flash("Invalid email or password", "error")
            form.password.errors.append("Invalid email or password")
            return render_template('security/custom_login.html', 
                                login_user_form=form,
                                error_cls="bg-red-50 text-red-700"), 200

        # Check if account is active
        if not user.active:
            flash("Account is disabled", "error")
            form.password.errors.append("Account is disabled")
            return render_template('security/custom_login.html', 
                                login_user_form=form,
                                error_cls="bg-red-50 text-red-700"), 200

        # Login successful using Flask-Login
        login_user(user, remember=form.remember.data)
        log_action(
            user.id,
            datetime.now(PACIFIC),
            ActionType.LOGIN,
            f"User \"ID{user.id}: {user.firstname} {user.lastname}\" logged in."
        )
        return redirect(url_for('auth.post_login_router'))

    return render_template('security/custom_login.html', 
                         login_user_form=form), 200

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
    ), 200

# if someone has multiple roles, it will route them from the highest privilege role they have.
# these privileges, in order, are admin, coordinator, instructor, student

@auth_bp.route('/post-login-router')
@login_required
def post_login_router():
    if current_user.has_role('admin'):
        return redirect(url_for('admin.admin_dashboard'))
    if current_user.has_role('scheduler'):
        return redirect(url_for('ta_coordinator.dashboard'))
    if current_user.has_role('instructor'):
        return redirect(url_for('instructors.dashboard'))
    if current_user.has_role('student'):
        return redirect(url_for('students.student_dashboard'))
    return redirect('/')

# ==============================
# LOGOUT
# ==============================

@auth_bp.route('/logout')
@flask_login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.index'))
