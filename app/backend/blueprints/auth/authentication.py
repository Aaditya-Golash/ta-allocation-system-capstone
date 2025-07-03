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
# @auth_bp.route('/signup', methods=['GET', 'POST'])
# def signup():
#     if request.method == 'POST':
        
#         email = request.form['email'] 

#         # Check if the user already exists
#         existing_user = User.query.filter_by(email=email).first()
#         if existing_user:
#             flash('User already exists', 'danger')
#             return render_template('signup.html')
        
#         try:
#             user, errors = create_user(request.form, request.files)
#             if errors:
#                 for error in errors:
#                     flash(error, 'danger')
#                 return render_template('signup.html')
#         except Exception as e:
#             db.session.rollback()
#             print(e)
#             flash('An unexpected error occurred. Please try again.', 'danger')
#             return render_template('signup.html')
        
#         flash('Signup successful!', 'success')
#         return redirect(url_for('auth.index'))

#     return render_template('signup.html')



# ==============================
# LOGIN
# ==============================



# ==============================
# LOGOUT
# ==============================
# @auth_bp.route('/logout')
# @jwt_required()
# def logout():
#     response = redirect(url_for('auth.login'))
#     unset_jwt_cookies(response)
#     flash("You have been logged out.", "info")
#     return response


def role_redirect_url(role):
    if role == 'student':
        return url_for('students.index')