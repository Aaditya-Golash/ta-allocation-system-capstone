from sqlalchemy import (
    Column, Integer, String, Boolean, Enum, ForeignKey, Date, Time, Text,
    TIMESTAMP, JSON, LargeBinary, UniqueConstraint, Index, DateTime
)
from sqlalchemy.orm import relationship
import enum
from sqlalchemy.sql import func
from app.extensions import db  # Make sure this matches your project structure

# --------------------
# ENUM DEFINITIONS (Merged from incoming model)
# --------------------

class DayOfWeek(enum.Enum):
    Monday = "Monday"
    Tuesday = "Tuesday"
    Wednesday = "Wednesday"
    Thursday = "Thursday"
    Friday = "Friday"
    Saturday = "Saturday"
    Sunday = "Sunday"

class TARequestStatus(enum.Enum):
    Pending = "Pending"
    InProgress = "In Progress"
    Filled = "Filled"

class ApplicationStatus(enum.Enum):
    Pending = "Pending"
    Rejected = "Rejected"
    Hired = "Hired"

class AssignmentStatus(enum.Enum):
    Pending = "Pending"
    Accepted = "Accepted"
    Declined = "Declined"

class QuestionType(enum.Enum):
    radio = "radio"
    checkbox = "checkbox"
    text = "text"
    dropdown = "dropdown"
    number = "number"

class ExportType(enum.Enum):
    CSV = "CSV"
    PDF = "PDF"

class RoleEnum(enum.Enum):  # Added from your version
    student = "student"
    instructor = "instructor"
    scheduler = "scheduler"
    admin = "admin"

# --------------------
# MODELS
# --------------------

class User(db.Model):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    cwl = Column(String(100), unique=True, nullable=True)  # From your version
    email = Column(String(100), unique=True, nullable=False)
    firstname = Column(String(100), nullable=False)
    lastname = Column(String(100), nullable=False)
    password_hash = Column(String(255), nullable=False)

    student_number = Column(String(20), nullable=True)
    student_program = Column(String(100), nullable=True)
    student_year = Column(String(10), nullable=True)
    student_academic_record_url = Column(String(255), nullable=True)
    student_schedule_url = Column(String(255), nullable=True)
    profile_picture_url = Column(String(255), nullable=True)
    profile_picture_data = Column(LargeBinary, nullable=True)  # Merged both picture fields

    theme = Column(String(10), default='light')  # From your version
    dob = Column(Date, nullable=True)           # From your version
    created_at = Column(DateTime, default=func.current_timestamp())  # Consistent with yours
    is_active = Column(Boolean, default=True)

    # --------------------
    # RELATIONSHIPS
    # --------------------
    roles = relationship("Role", secondary="user_roles", back_populates="users", lazy='joined')
    courses_instructing = relationship("Course", foreign_keys="Course.instructor_id", back_populates="instructor")
    courses_coordinating = relationship("Course", foreign_keys="Course.coordinator_id", back_populates="coordinator")

    ta_requests = relationship("TARequest", back_populates="instructor", foreign_keys="TARequest.instructor_id")
    ta_applications = relationship("TAApplication", back_populates="student", foreign_keys="TAApplication.student_id")
    ta_assignments = relationship("TAAssignment", back_populates="student", foreign_keys="TAAssignment.student_id")

    scheduler_assignments = relationship("TAAssignment", back_populates="scheduler", foreign_keys="TAAssignment.scheduler_id")
    admin_assignments = relationship("TAAssignment", back_populates="admin", foreign_keys="TAAssignment.admin_id")

    reviews_written = relationship("TAReview", back_populates="reviewer", foreign_keys="TAReview.reviewer_id")
    reviews_received = relationship("TAReview", back_populates="student", foreign_keys="TAReview.student_id")

    student_application_responses = relationship("StudentApplicationResponse", back_populates="student")
    student_profile = relationship("StudentProfile", uselist=False, back_populates="user")
    student_availability = relationship("StudentAvailability", back_populates="user")

    export_logs = relationship("ExportLog", back_populates="generated_by_user")


class Role(db.Model):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True)
    role_name = Column(String(50), unique=True, nullable=False)

    users = relationship("User", secondary="user_roles", back_populates="roles")


class UserRole(db.Model):
    __tablename__ = "user_roles"
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    role_id = Column(Integer, ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True)

    __table_args__ = (
        Index('ix_user_roles_user_id', 'user_id'),
        Index('ix_user_roles_role_id', 'role_id'),
    )
