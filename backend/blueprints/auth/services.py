import os
from werkzeug.security import generate_password_hash
from werkzeug.utils import secure_filename
from app.models import User, RoleEnum
from app.extensions import db

UPLOAD_FOLDER = 'backend/uploads'

def get_file_bytes(file):
    if file and file.filename:
        return file.read()
    return None

def create_user(form, files):
    email = form['email']
    password = form['password']
    student_number = form.get('student_number')
    student_program = form.get('program')
    year = form.get('year')

    resume_path = get_file_bytes(files.get("resume"))
    schedule_path = get_file_bytes(files.get("schedule"))
    profile_path = get_file_bytes(files.get("profile_photo"))

    new_user = User(
        email=email,
        password_hash=generate_password_hash(password),
        role=RoleEnum.student,
        student_number=student_number,
        student_program=student_program,
        student_year=int(year) if year else None,
        student_academic_record=resume_path,
        student_schedule=schedule_path,
        profile_picture=profile_path
    )

    db.session.add(new_user)
    db.session.commit()
    return new_user
