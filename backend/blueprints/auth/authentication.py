from flask import Blueprint, render_template, request, redirect, url_for, jsonify, flash, session
from backend.blueprints.auth.services import create_user
from werkzeug.security import check_password_hash, generate_password_hash
from flask_jwt_extended import create_access_token, jwt_required, unset_jwt_cookies, set_access_cookies
from werkzeug.utils import secure_filename
from app.models import User
from app.extensions import db
import os
import datetime

# Blueprint for auth routes
auth_bp = Blueprint('auth', __name__)

UPLOAD_FOLDER = 'app/static/uploads'
# auth_bp.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
# Ensure the upload folder exists

UPLOAD_FOLDER = 'app/static/uploads'
# auth_bp.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
# Ensure the upload folder exists

# Home page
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

        # Check if email already exists
        if User.query.filter_by(email=email).first():
            flash("Email already registered.", "error")
            return redirect(url_for('auth.signup'))

        # Check if passwords match
        if request.form['password'] != request.form.get('confirm_password'):
            flash("Passwords do not match.", "error")
            return redirect(url_for('auth.signup'))

        try:
            # Create user using helper from services.py
            create_user(request.form, request.files)
            flash("Account created successfully. You may now log in.", "success")
        except Exception as e:
            db.session.rollback()
            flash("Error creating account. Please try again later.", "error")
            return redirect(url_for('auth.signup'))

        return redirect(url_for('auth.login'))

    return render_template('signup.html')

# ==============================
# LOGIN
# ==============================
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        # Fetch user by email
        user = User.query.filter_by(email=email).first()

        # Verify password
        if not user or not check_password_hash(user.password_hash, password):
            flash("Invalid email or password.", "error")
            return redirect(url_for('auth.login'))

        # Create JWT access token with proper subject + claims
        access_token = create_access_token(
            identity=str(user.id),  # Subject must be a string
            additional_claims={
                "role": user.role.value,
                "email": user.email
            },
            expires_delta=datetime.timedelta(days=1)
        )

        # Set JWT in cookie and redirect
        response = redirect(url_for('auth.index'))
        set_access_cookies(response, access_token)
        flash("Logged in successfully.", "success")
        return response

    return render_template('login.html')


# ==============================
# LOGOUT
# ==============================
@auth_bp.route('/logout', methods=['GET'])
@jwt_required()  # Only logged-in users can access
def logout():
    response = redirect(url_for('auth.login'))
    unset_jwt_cookies(response)  # Clear JWT from cookies
    flash("You have been logged out.", "info")
    return response