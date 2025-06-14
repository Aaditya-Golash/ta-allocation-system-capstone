import os
from werkzeug.security import generate_password_hash
from werkzeug.utils import secure_filename

from app.models import User, RoleEnum
from app.extensions import db

UPLOAD_FOLDER = 'backend/uploads'

def create_user(form, files):
    email = form['email']
    password = form['password']
    student_number = form.get('student_number')
    program = form.get('program')
    year = form.get('year')

    new_user = User(
        email=email,
        password_hash=generate_password_hash(password),
        role=RoleEnum.student,
        student_number=student_number,
        student_program=program,
        student_year=int(year) if year else None
    )

    db.session.add(new_user)
    db.session.commit()
    return new_user
