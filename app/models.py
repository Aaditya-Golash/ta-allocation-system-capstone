from app.extensions import db
from sqlalchemy import Enum
import enum
from datetime import date

class RoleEnum(enum.Enum):
    student = "student"
    instructor = "instructor"
    scheduler = "scheduler"
    admin = "admin"

class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    cwl = db.Column(db.String(100), unique=True, nullable=True)
    firstname = db.Column(db.String(100), nullable=True)
    lastname = db.Column(db.String(100), nullable=True)
    email = db.Column(db.String(100), unique=True, nullable=False)
    firstname = db.Column(db.String(100), nullable=True)
    lastname = db.Column(db.String(100), nullable=True)
    password_hash = db.Column(db.String(255), nullable=False)
    student_number = db.Column(db.String(20), nullable=True)
    student_program = db.Column(db.String(100), nullable=True)
    student_year = db.Column(db.String(10), nullable=True)
    student_academic_record = db.Column(db.LargeBinary)
    student_schedule = db.Column(db.LargeBinary, nullable=True)       # <-- FIXED
    profile_picture = db.Column(db.LargeBinary, nullable=True)        # <-- FIXED
    profile_picture_url = db.Column(db.String(255), nullable=True)
    role = db.Column(Enum(RoleEnum), default=RoleEnum.student, nullable=False)
    theme = db.Column(db.String(10), default='light')  # Add this to User class
    dob = db.Column(db.Date, nullable=True)
