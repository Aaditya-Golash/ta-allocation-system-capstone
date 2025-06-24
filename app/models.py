import enum
from datetime import date
from app.extensions import db
from sqlalchemy import Enum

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
    password_hash = db.Column(db.String(255), nullable=False)

    student_number = db.Column(db.String(20), nullable=True)
    student_program = db.Column(db.String(100), nullable=True)
    student_year = db.Column(db.String(10), nullable=True)
    student_academic_record_url = db.Column(db.String(255), nullable=True)
    student_schedule_url = db.Column(db.String(255), nullable=True)
    profile_picture_url = db.Column(db.String(255), nullable=True)
    profile_picture = db.Column(db.LargeBinary, nullable=True)

    theme = db.Column(db.String(10), default='light')
    dob = db.Column(db.Date, nullable=True)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    is_active = db.Column(db.Boolean, default=True)

    roles = db.relationship(
        'Role',
        secondary='user_roles',
        backref='users',
        lazy='joined'
    )

class Role(db.Model):
    __tablename__ = 'roles'
    id = db.Column(db.Integer, primary_key=True)
    role_name = db.Column(db.String(50), unique=True, nullable=False)

class UserRole(db.Model):
    __tablename__ = 'user_roles'
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), primary_key=True)
    role_id = db.Column(db.Integer, db.ForeignKey('roles.id'), primary_key=True)
