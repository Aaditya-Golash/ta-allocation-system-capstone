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
        #TO DO: Check Signup Form for name of the fields
        # first_name = request.form['firstname']
        # last_name = request.form['lastname'] 
        email = request.form['email'] 
        password = request.form['password'] 
        student_number = request.form['student_number'] 
        student_program = request.form['student_program'] 
        student_year = request.form['student_year'] 

        password_hash = generate_password_hash(password)

        # Check if the user already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return render_template('signup.html', error='User already exists') #Check Signup Form
        
        # Create a new user
        new_user = User(
                        # firstname=first_name,
                        # lastname=last_name,
                        email=email,
                        password_hash=password_hash,
                        role='student',
                        student_number=student_number,
                        student_program=student_program,
                        student_year=student_year)
        db.session.add(new_user)
        db.session.commit()

        error_messages = []
        uploaded_files = []

        #TO DO: Check Signup Form for name of the fields
        student_academic_record = request.files.get('student_academic_record') 
        student_schedule = request.files.get('student_schedule')
        student_profile_picture = request.files.get('student_profile_picture')

        # Check extensions and save files
        if student_academic_record and student_academic_record.filename != '':
            ext = student_academic_record.filename.rsplit('.', 1)[-1].lower()
            if ext in ALLOWED_EXTENSIONS['student_academic_record']:
                new_user.student_academic_record = student_academic_record.read()
                # filename = f"{new_user.id}_record.{ext}"
                # filepath = os.path.join(UPLOAD_FOLDER, filename)
                # student_academic_record.save(filepath)
                # new_user.student_academic_record = filename
                # uploaded_files.append(filepath)
            else:
                error_messages.append("Invalid file type for academic record. Please upload a PDF.")
        else:
            error_messages.append("Academic record file is missing.")

        if student_schedule and student_schedule.filename != '':
            ext = student_schedule.filename.rsplit('.', 1)[-1].lower()
            if ext in ALLOWED_EXTENSIONS['student_schedule']:
                new_user.student_schedule = student_schedule.read()
                # filename = f"{new_user.id}_schedule.{ext}"
                # filepath = os.path.join(UPLOAD_FOLDER, filename)
                # student_schedule.save(filepath)
                # new_user.student_schedule = filename
                # uploaded_files.append(filepath)
            else:
                error_messages.append("Invalid file type for schedule. Please upload a PDF.")
        else:
            error_messages.append("Schedule file is missing.")

        if student_profile_picture and student_profile_picture.filename != '':
            ext = student_profile_picture.filename.rsplit('.', 1)[-1].lower()
            if ext in ALLOWED_EXTENSIONS['student_profile_picture']:
                new_user.profile_picture = student_profile_picture.read()
                # filename = f"{new_user.id}_profile.{ext}"
                # filepath = os.path.join(UPLOAD_FOLDER, filename)
                # student_profile_picture.save(filepath)
                # new_user.student_profile_picture = filename
                # uploaded_files.append(filepath)
            else:
                allowed = "', '".join(ALLOWED_EXTENSIONS['student_profile_picture'])
                error_messages.append(f"Invalid file type for profile picture. Allowed types: '{allowed}'.")

        db.session.commit()
        
        if error_messages:
            for fpath in uploaded_files:
                if os.path.exists(fpath):
                    os.remove(fpath)
                
            db.session.delete(new_user)  # rollback
            db.session.commit()
            return render_template('signup.html', error="\n".join(error_messages))
       
        return redirect(url_for('auth.index'))

    return render_template('signup.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():

    return render_template('login.html')


@auth_bp.route('/logout', methods=['GET', 'POST'])
def logout():

    return render_template('logout.html')