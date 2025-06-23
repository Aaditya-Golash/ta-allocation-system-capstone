from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.backend.blueprints.auth.services import create_user
from werkzeug.security import check_password_hash
from flask_jwt_extended import create_access_token, jwt_required, unset_jwt_cookies, set_access_cookies
from app.models import User
from app.extensions import db
import datetime

auth_bp = Blueprint('auth', __name__)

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
        return redirect(url_for('student_dashboard.html'))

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
                "role": user.role.value,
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


def role_redirect_url(role):
    if role == 'student':
        return url_for('students.index')