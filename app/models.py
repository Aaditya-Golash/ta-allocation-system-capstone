from app.extensions import db
from sqlalchemy import Enum
import enum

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
    role = db.Column(Enum(RoleEnum), default=RoleEnum.student, nullable=False)
class Course(db.Model):
    __tablename__ = 'courses'
    id = db.Column(db.Integer, primary_key=True)
    course_code = db.Column(db.String(100), nullable=False)
    title = db.Column(db.String(255))
    term = db.Column(db.String(50))
    instructor_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    category = db.Column(db.String(50))

class TARequest(db.Model):
    __tablename__ = 'ta_requests'
    id = db.Column(db.Integer, primary_key=True)
    instructor_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    status = db.Column(db.Enum('Pending', 'In Progress', 'Filled'), default='Pending')
    num_requested_tas = db.Column(db.Integer)
    prior_course_taken = db.Column(db.Boolean)
    minimum_grade = db.Column(db.String(10))
    course_taken_within = db.Column(db.String(50))
    academic_level = db.Column(db.String(50))
    ta_experience_preferred = db.Column(db.Boolean)
    preferred_students = db.Column(db.String(255))
    minimum_ta_rating = db.Column(db.String(50))

class TAApplication(db.Model):
    __tablename__ = 'ta_applications'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    application_date = db.Column(db.DateTime)
    status = db.Column(db.Enum('Pending', 'Rejected', 'Hired'), default='Pending')

