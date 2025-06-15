from app.extensions import db
import enum

class RoleEnum(enum.Enum):
    student = "student"
    instructor = "instructor"
    scheduler = "scheduler"
    admin = "admin"

from app.extensions import db
from sqlalchemy import Enum

class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    cwl = db.Column(db.String(100), unique=True, nullable=True)
    email = db.Column(db.String(100), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=True)
    password_hash = db.Column(db.String(255), nullable=False)
    student_number = db.Column(db.String(20), nullable=True)
    student_program = db.Column(db.String(100), nullable=True)
    student_year = db.Column(db.String(10), nullable=True)
    student_academic_record_url = db.Column(db.String(255), nullable=True)
    student_schedule_url = db.Column(db.String(255), nullable=True)
    profile_picture_url = db.Column(db.String(255), nullable=True)
    role = db.Column(Enum(RoleEnum), default=RoleEnum.student, nullable=False)
