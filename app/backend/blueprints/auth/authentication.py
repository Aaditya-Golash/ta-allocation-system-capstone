from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.models import User
from app.extensions import db
from flask_security import current_user, login_required
from flask_security.utils import hash_password, get_message
import datetime

from app.backend.forms.signup_form import ExtendedRegisterForm
from app.backend.blueprints.auth.services import post_register_handler
from app.extensions import security, db

auth_bp = Blueprint('auth', __name__)

# Home Page
@auth_bp.route('/')
def index():
    return render_template('index.html')

# ==============================
# SIGNUP
# ==============================

@auth_bp.route('/user_register', methods=['GET', 'POST'])
def user_register():
    """
    A temporary, manual registration view for debugging the entire registration pipeline.
    """
    # Initialize the form we want to test
    form = ExtendedRegisterForm()

    # The validate_on_submit() method checks if it's a POST request AND if it's valid.
    if form.validate_on_submit():
        # If we get inside this block, it means form validation has PASSED.
        print("\n" + "="*20 + " MANUAL REGISTER: FORM VALIDATED " + "="*20)

        # We wrap the database operations in a try/except block to catch errors
        try:
            # Get a reference to the security datastore
            datastore = security.datastore
            
            # Create the user object using the datastore.
            # This ensures basic security fields are handled.
            user = datastore.create_user(
                email=form.email.data,
                password=hash_password(form.password.data),
                # Map the form fields to the User model attributes EXACTLY
                firstname=form.firstname.data,
                lastname=form.lastname.data,
                student_number=form.student_number.data
                # Note: We don't add program/year/files here. That's the handler's job.
            )
            print(f"MANUAL REGISTER: User object created for {user.email}")

            # Now, manually call your post-registration handler
            # to assign roles and save custom data.
            print("MANUAL REGISTER: About to call post_register_handler...")
            post_register_handler(form, user)
            print("MANUAL REGISTER: Returned from post_register_handler.")

            # Commit the transaction to save the user, roles, and custom data to the DB
            datastore.commit()
            print("MANUAL REGISTER: Database commit successful.")

            # Flash a simple success message and redirect to the login page
            flash("Registration successful! Please log in.", "success")
            return redirect(url_for('security.login'))

        except Exception as e:
            # If anything goes wrong during user creation or the handler, catch it
            print(f"MANUAL REGISTER: AN EXCEPTION OCCURRED: {e}")
            # Important: Roll back the transaction so we don't leave a partial user in the DB
            db.session.rollback()
            flash("An error occurred during registration. Please try again.", "error")
            # Fall through to re-render the form page below

    # This 'else' block runs if it's a GET request OR if form validation failed on POST
    else:
        # We only want to print errors on a failed POST submission, not a GET page load
        if request.method == 'POST':
            print("\n" + "="*20 + " FORM VALIDATION FAILED " + "="*20)
            # This dictionary contains all the validation errors. E.g., {'email': ['Invalid email.']}
            print("Validation Errors:", form.errors)
            print("="*60 + "\n")

    # This is the fallback: render the registration page.
    # This happens on the initial GET request and after a failed POST.
    return render_template(
        'security/custom_signup.html',
        register_user_form=form # Pass the form object to the template
    )

# ==============================
# LOGIN
# ==============================

# this function is responsible for routing users to the correct page after they sign in.
# if someone has multiple roles, it will route them from the highest privilege role they have.
# these privileges, in order, are admin, coordinator, instructor, student
@login_required
@auth_bp.route('/post-login-router')
def post_login_router():
    if current_user.has_role('admin'):
        return redirect(url_for('admin.admin_dashboard'))
    if current_user.has_role('scheduler'):
        return redirect(url_for('ta_coordinator.dashboard'))
    if current_user.has_role('instructor'):
        return redirect(url_for('instructors.index'))
    if current_user.has_role('student'):
        return redirect(url_for('students.student_dashboard'))
    return redirect('/')

# ==============================
# LOGOUT
# ==============================
