from flask import Blueprint, render_template, request, redirect, url_for, flash
from backend.blueprints.auth.services import create_user
from werkzeug.security import check_password_hash, generate_password_hash
from flask_jwt_extended import (
    create_access_token, 
    jwt_required, 
    unset_jwt_cookies, 
    set_access_cookies,
    get_jwt_identity
)
from app.models import User
from app.extensions import db
import datetime
import os
from werkzeug.utils import secure_filename

auth_bp = Blueprint('auth', __name__, template_folder='app/templates')


# Home Page
@auth_bp.route('/')
def index():
    return render_template('index.html')


# ==============================
# SIGNUP
# ==============================
@auth_bp.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        email = request.form['email'] 

        # Check if the user already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash('User already exists', 'danger')
            return render_template('signup.html')
        
        try:
            user, errors = create_user(request.form, request.files)
            if errors:
                for error in errors:
                    flash(error, 'danger')
                return render_template('signup.html')
        except Exception as e:
            db.session.rollback()
            print(e)
            flash('An unexpected error occurred. Please try again.', 'danger')
            return render_template('signup.html')
        
        flash('Signup successful!', 'success')
        return redirect(url_for('auth.index'))

    return render_template('signup.html')


# ==============================
# LOGIN
# ==============================
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        user = User.query.filter_by(email=email).first()

        if not user or not check_password_hash(user.password_hash, password):
            flash("Invalid email or password.", "danger")
            return render_template('login.html')

        access_token = create_access_token(
            identity=str(user.id),
            additional_claims={
                "role": user.roles[0].role_name if user.roles else "unknown",
                "email": user.email
            },
            expires_delta=datetime.timedelta(days=1)
        )

        response = redirect(url_for('auth.login'))
        set_access_cookies(response, access_token)
        flash("Logged in successfully.", "success")
        return response

    return render_template('login.html')


# ==============================
# LOGOUT
# ==============================
@auth_bp.route('/logout')
@jwt_required()
def logout():
    response = redirect(url_for('auth.login'))
    unset_jwt_cookies(response)
    flash("You have been logged out.", "info")
    return response


# ==============================
# SETTINGS PAGE (TEMPORARY VERSION — NO JWT)
# ==============================
@auth_bp.route('/settings', methods=['GET', 'POST'])
# @jwt_required()
def settings():
    # TEMP: Manually set user ID for testing
    try:
        user_id = 1
        user = User.query.get(user_id)
        print("User object:", user)

        if user is None:
            return "❌ No user found with id=1", 404

    except Exception as e:
        print("🔥 Error in /settings route:", e)
        return f"Error: {e}", 500

    if request.method == 'POST':
        # ==============================
        # Password Update Logic
        # ==============================
        old_password = request.form.get('old_password')
        new_password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        if new_password or confirm_password:
            if not check_password_hash(user.password_hash, old_password):
                flash("Old password is incorrect.", "danger")
                return render_template('settings.html', user=user)

            if new_password != confirm_password:
                flash("New passwords do not match.", "danger")
                return render_template('settings.html', user=user)

            user.password_hash = generate_password_hash(new_password)
            db.session.commit()
            flash("Password updated successfully.", "success")

        # ==============================
        # Profile Picture Upload Logic
        # ==============================
        profile_pic = request.files.get('profile_pic')
        if profile_pic and profile_pic.filename:
            filename = secure_filename(profile_pic.filename)
            upload_path = os.path.join('app', 'static', 'uploads', filename)
            os.makedirs(os.path.dirname(upload_path), exist_ok=True)
            profile_pic.save(upload_path)
            user.profile_picture = profile_pic.read()
            user.profile_picture_url = filename
            db.session.commit()
            flash("Profile picture updated.", "success")

        # ==============================
        # Name, Email, DOB, and Theme Update Logic
        # ==============================
        updated = False

        name = request.form.get('name')
        dob = request.form.get('dob')
        email = request.form.get('email')
        theme = request.form.get('theme')

        if name:
            parts = name.strip().split(" ", 1)
            user.firstname = parts[0]
            user.lastname = parts[1] if len(parts) > 1 else ""

        if email and email != user.email:
            existing_email = User.query.filter_by(email=email).first()
            if existing_email and existing_email.id != user.id:
                flash("Email is already taken.", "danger")
                return render_template('settings.html', user=user)
            user.email = email
            updated = True

        if dob:
            user.dob = dob
            updated = True

        if theme in ['light', 'dark']:
            user.theme = theme
            updated = True

        if updated:
            db.session.commit()
            flash("User info updated successfully.", "success")

        return render_template('settings.html', user=user)

    return render_template('settings.html', user=user)


def role_redirect_url(role):
    if role == 'student':
        return url_for('students.index')
