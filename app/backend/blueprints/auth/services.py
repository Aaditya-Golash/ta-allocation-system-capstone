import os
from werkzeug.security import generate_password_hash
from flask import current_app
from werkzeug.utils import secure_filename
from app.models import User
from app.extensions import db

UPLOAD_FOLDER = 'backend/uploads'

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

def get_file_bytes(file):
    if file and file.filename:
        return file.read()
    return None

def create_user(form, files):
    #TO DO: Check Signup Form for name of the fields
    first_name = form['firstName']
    last_name = form['lastName'] 
    email = form['email']
    password = form['password'] 
    student_number = form['student_number'] 
    student_program = form['student_program'] 
    student_year = form['student_year'] 
    password = generate_password_hash(password)

    # Create a new user
    new_user = User(
                    firstname=first_name,
                    lastname=last_name,
                    email=email,
                    password=password,
                    student_number=student_number,
                    student_program=student_program,
                    student_year=student_year)
    db.session.add(new_user)
    db.session.commit()

    error_messages = []
    uploaded_files = []

    #TO DO: Check Signup Form for name of the fields
    student_academic_record = files.get('academic_record')
    student_schedule = files.get('student_schedule')
    student_profile_picture = files.get('student_profile_picture')

    # Check extensions and save files
    if student_academic_record and student_academic_record.filename != '':
        ext = student_academic_record.filename.rsplit('.', 1)[-1].lower()
        if ext in ALLOWED_EXTENSIONS['student_academic_record']:
            new_user.student_academic_record = get_file_bytes(student_academic_record)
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
            new_user.student_schedule = get_file_bytes(student_schedule)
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
            new_user.profile_picture = get_file_bytes(student_profile_picture)
            # filename = f"{new_user.id}_profile.{ext}"
            # filepath = os.path.join(UPLOAD_FOLDER, filename)
            # student_profile_picture.save(filepath)
            # new_user.student_profile_picture = filename
            # uploaded_files.append(filepath)
        else:
            allowed = "', '".join(sorted(ALLOWED_EXTENSIONS['student_profile_picture']))
            error_messages.append(f"Invalid file type for profile picture. Allowed types: '{allowed}'.")


    if error_messages:
            for fpath in uploaded_files:
                if os.path.exists(fpath):
                    os.remove(fpath)
                
            db.session.delete(new_user)  # rollback
            db.session.commit()
            return None, error_messages
    
    db.session.commit()
    return new_user, None


# helper function to ensure that files are saved and uploaded securely
def save_file(file, user_id, file_type):
    if not file:
        return None
    
    upload_folder = current_app.config['UPLOAD_FOLDER']

    filename = secure_filename(f"{user_id}_{file_type}_{file.filename}")

    user_upload_dir = os.path.join(upload_folder, str(user_id))
    os.makedirs(user_upload_dir, exist_ok=True)

    file_path = os.path.join(user_upload_dir, filename)
    file.save(file_path)

    return file_path

# after the user is registered, this saves the extra data not handled by Flask-Security from the form into the user object before it is put into the db
def post_register_handler(form, user):

    db.session.flush()

    user.student_profile_picture_path = save_file(form.student_profile_picture.data, user.id, 'profile')

    return