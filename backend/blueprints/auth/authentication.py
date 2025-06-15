from flask import Blueprint, render_template, request, redirect, url_for
from backend.blueprints.auth.services import create_user
from werkzeug.security import generate_password_hash
from werkzeug.utils import secure_filename
from app.models import User
from app.extensions import db
import os

auth_bp = Blueprint('auth', __name__)

UPLOAD_FOLDER = 'app/static/uploads'
# auth_bp.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
# Ensure the upload folder exists
import os
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

ALLOWED_EXTENSIONS = {
    'student_academic_record': {'pdf'},
    'student_schedule': {'pdf'},
    'student_profile_picture': {'png', 'jpg', 'jpeg'}
}

@auth_bp.route('/')
def index():
    return render_template('index.html')

@auth_bp.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        
        email = request.form['email'] 

        # Check if the user already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return render_template('signup.html', error='User already exists') #Check Signup Form
        
        try:
            user, errors = create_user(request.form, request.files)
            if errors:
                return render_template('signup.html', error="\n".join(errors))
        except Exception as e:
            db.session.rollback()
            return str(e), 500
       
        return redirect(url_for('auth.index'))

    return render_template('signup.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():

    return render_template('login.html')


@auth_bp.route('/logout', methods=['GET', 'POST'])
def logout():

    return render_template('logout.html')