from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_security import current_user, login_required, login_user
from flask_security.utils import hash_password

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
            
            # Handle post-registration tasks
            post_register_handler(form, user)

<<<<<<<<< Temporary merge branch 1
            # Refresh user object from database to ensure all data is properly loaded
            db.session.refresh(user)

            # Automatically log in the new user
            login_user(user)
            
            # Clear any existing profile data from session for new user
            session.pop('student_profile', None)
            
            # For students, redirect to build profile page
            if user.has_role('student'):
                # Mark this as a new user signup so post_login_router knows to redirect to build profile
                session['new_user_signup'] = True
                # Remove flash message to avoid clutter
                return redirect(url_for('students.build_profile'))
            else:
                # For other roles, redirect to their respective dashboards
                flash("Registration successful!", "success")
                return redirect(url_for('auth.post_login_router'))
=========
            flash("Registration successful! Please log in.", "success")
            log_action(
                user_id,
                datetime.now(),
                ActionType.NEW_USER,
                f"User \"ID{user.id}: {user.firstname} {user.lastname}\" was registered."
            )
            return redirect(url_for('security.login'))
>>>>>>>>> Temporary merge branch 2

        except Exception as e:
            # Ensure proper rollback if anything went wrong
            db.session.rollback()
            print(f"REGISTER VIEW: An exception was caught: {e}")
            
            # Provide more specific error messages
            error_msg = str(e)
            if "email" in error_msg.lower():
                flash("This email address is already registered. Please use a different email or try logging in.", "error")
            elif "student_number" in error_msg.lower():
                flash("This student number is already registered. Please check your student number or contact support.", "error")
            else:
                flash(f"Registration failed: {error_msg}", "error")
            # Fall through to re-render the form

    elif request.method == 'POST':
        # form.validate_on_submit() was False
        print(f"REGISTER VALIDATION ERRORS: {form.errors}")

    return render_template(
        'security/custom_signup.html',
        register_user_form=form
    )

# ==============================
# LOGIN ROUTER
# ==============================

# this function is responsible for routing users to the correct page after they sign in.
# if someone has multiple roles, it will route them from the highest privilege role they have.
# these privileges, in order, are admin, coordinator, instructor, student
@auth_bp.route('/post-login-router')
@login_required
def post_login_router():
<<<<<<<<< Temporary merge branch 1
=========
    log_action(
        current_user.id,
        datetime.now(),
        ActionType.LOGIN,
        f'User "ID{current_user.id}: {current_user.firstname} {current_user.lastname}" logged in.'
    )
>>>>>>>>> Temporary merge branch 2
    if current_user.has_role('admin'):
        return redirect(url_for('admin.admin_dashboard'))
    if current_user.has_role('scheduler'):
        return redirect(url_for('ta_coordinator.dashboard'))
    if current_user.has_role('instructor'):
        return redirect(url_for('instructors.dashboard'))
    if current_user.has_role('student'):
        # For returning users, go directly to candidate home
        # Only redirect to build profile if it's a brand new user (just signed up)
        from flask import session
        
        # Check if this is a new user who just signed up (has a flag in session)
        is_new_signup = session.get('new_user_signup', False)
        
        if is_new_signup:
            # Clear the flag and check if they need to complete profile
            session.pop('new_user_signup', None)
            profile = session.get('student_profile')
            
            # If profile exists but doesn't match current user, clear it
            if profile and profile.get('email') and profile.get('email') != current_user.email:
                session.pop('student_profile', None)
                profile = None
            
            if not profile or not profile.get('student_number'):
                return redirect(url_for('students.build_profile'))
        
        # For all other cases (returning users), go to candidate home
        return redirect(url_for('students.candidate_home'))
    return redirect('/')


@auth_bp.route('/logout')
@login_required  
def logout():
    """Custom logout to clear session data"""
    from flask_security import logout_user
    from flask import session
    
    # Clear all session data
    session.clear()
    
    # Log out the user
    logout_user()
    
    # Don't show logout message to keep login page clean
    return redirect(url_for('security.login'))