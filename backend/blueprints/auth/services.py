import os
from werkzeug.security import generate_password_hash
from werkzeug.utils import secure_filename
from app.models import User, RoleEnum
from app.extensions import db

UPLOAD_FOLDER = 'backend/uploads'

def save_file(file, folder):
    if file and file.filename:
        filename = secure_filename(file.filename)
        upload_dir = os.path.join(UPLOAD_FOLDER, folder)
        os.makedirs(upload_dir, exist_ok=True)
        file_path = os.path.join(upload_dir, filename)
        file.save(file_path)
        return file_path
    return None

def create_user(form, files):
    email = form['email']
    password = form['password']
    student_number = form.get('student_number')
    student_program = form.get('program')
    year = form.get('year')

    resume_path = save_file(files.get("resume"), 'resumes')
    schedule_path = save_file(files.get("schedule"), 'schedules')
    profile_path = save_file(files.get("profile_photo"), 'profiles')

    new_user = User(
        email=email,
        password_hash=generate_password_hash(password),
        role=RoleEnum.student,
        student_number=student_number,
        student_program=student_program,
        student_year=int(year) if year else None,
        student_academic_record_url=resume_path,
        student_schedule_url=schedule_path,
        profile_picture_url=profile_path
    )

    db.session.add(new_user)
    db.session.commit()
    return new_user
