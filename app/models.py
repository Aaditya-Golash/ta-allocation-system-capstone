from sqlalchemy import (
    Column, Integer, String, Boolean, Enum, ForeignKey, Date, Time, Text,
    TIMESTAMP, JSON, LargeBinary, UniqueConstraint, Index
)
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
import enum
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.sql import func

Base = declarative_base()

DATABASE_URL = (
    f"mysql+pymysql://{os.environ.get('DB_USER', 'root')}:"
    f"{os.environ.get('DB_PASSWORD', '')}@"
    f"{os.environ.get('DB_HOST', 'localhost')}:"
    f"{os.environ.get('DB_PORT', '3306')}/"
    f"{os.environ.get('DB_NAME', 'ta_allocation')}"
)
engine = create_engine(DATABASE_URL, echo=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Enum definitions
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


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    cwl = Column(String(100), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    firstname = Column(String(100), nullable=False)
    lastname = Column(String(100), nullable=False)
    password_hash = Column(String(255), nullable=False)
    student_number = Column(String(20))
    student_program = Column(String(100))
    student_year = Column(Integer)
    student_academic_record_url = Column(String(255))
    student_schedule_url = Column(String(255))
    profile_picture_url = Column(String(255))
    created_at = Column(TIMESTAMP, server_default=func.now())
    is_active = Column(Boolean, default=True)

    # Relationships
    roles = relationship("Role", secondary="user_roles", back_populates="users")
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

class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    role_name = Column(String(50), unique=True, nullable=False)

    users = relationship("User", secondary="user_roles", back_populates="roles")

class UserRole(Base):
    __tablename__ = "user_roles"
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    role_id = Column(Integer, ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True)

    Index('ix_user_roles_user_id', 'user_id')
    Index('ix_user_roles_role_id', 'role_id')

class Course(Base):
    __tablename__ = "courses"
    __table_args__ = (UniqueConstraint("course_code", "term", "section", name="uix_course_term_section"),)

    id = Column(Integer, primary_key=True, autoincrement=True)
    course_code = Column(String(100), nullable=False)
    title = Column(String(255))
    section = Column(String(10), nullable=False)
    term = Column(String(50))
    instructor_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), index=True)
    category = Column(String(50))
    coordinator_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"))

    instructor = relationship("User", foreign_keys=[instructor_id], back_populates="courses_instructing")
    coordinator = relationship("User", foreign_keys=[coordinator_id], back_populates="courses_coordinating")

    schedules = relationship("CourseSchedule", back_populates="course", cascade="all, delete-orphan")
    lab_schedules = relationship("LabSchedule", back_populates="course", cascade="all, delete-orphan")

    ta_requests = relationship("TARequest", back_populates="course")
    ta_applications = relationship("TAApplication", back_populates="course")
    ta_assignments = relationship("TAAssignment", back_populates="course")
    ta_reviews = relationship("TAReview", back_populates="course")

class CourseSchedule(Base):
    __tablename__ = "course_schedule"

    id = Column(Integer, primary_key=True, autoincrement=True)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True)
    day_of_week = Column(Enum(DayOfWeek), nullable=False)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)

    course = relationship("Course", back_populates="schedules")

class LabSchedule(Base):
    __tablename__ = "lab_schedule"

    id = Column(Integer, primary_key=True, autoincrement=True)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True)
    day_of_week = Column(Enum(DayOfWeek), nullable=False)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)

    course = relationship("Course", back_populates="lab_schedules")

class TARequest(Base):
    __tablename__ = "ta_requests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    instructor_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), index=True)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True)
    status = Column(Enum(TARequestStatus), default=TARequestStatus.Pending)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    instructor = relationship("User", back_populates="ta_requests")
    course = relationship("Course", back_populates="ta_requests")

    request_responses = relationship("InstructorRequestResponse", back_populates="ta_request", cascade="all, delete-orphan")

class InstructorRequestQuestion(Base):
    __tablename__ = "instructor_request_questions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    question_text = Column(Text, nullable=False)
    question_type = Column(Enum(QuestionType), nullable=False)
    is_required = Column(Boolean, default=True)
    order_index = Column(Integer, nullable=False)
    choices = Column(Text)

    responses = relationship("InstructorRequestResponse", back_populates="question", cascade="all, delete-orphan")

class InstructorRequestResponse(Base):
    __tablename__ = "instructor_request_responses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    request_id = Column(Integer, ForeignKey("ta_requests.id", ondelete="CASCADE"), nullable=False, index=True)
    r_question_id = Column(Integer, ForeignKey("instructor_request_questions.id", ondelete="CASCADE"), nullable=False, index=True)
    r_responses_details = Column(JSON)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    ta_request = relationship("TARequest", back_populates="request_responses")
    question = relationship("InstructorRequestQuestion", back_populates="responses")

class TAApplication(Base):
    __tablename__ = "ta_applications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True)
    application_date = Column(TIMESTAMP, server_default=func.now())
    status = Column(Enum(ApplicationStatus), default=ApplicationStatus.Pending)

    student = relationship("User", back_populates="ta_applications")
    course = relationship("Course", back_populates="ta_applications")

class TAAssignment(Base):
    __tablename__ = "ta_assignments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True)
    scheduler_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), index=True)
    admin_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), index=True)
    staff_email = Column(String(100), nullable=False)
    assignment_start_date = Column(Date, nullable=False)
    assignment_end_date = Column(Date, nullable=False)
    lab_section = Column(String(50))
    is_active = Column(Boolean, default=True)
    auto_expire = Column(Boolean, default=False)
    expired_by_admin = Column(Boolean, default=False)
    status = Column(Enum(AssignmentStatus), default=AssignmentStatus.Pending)
    assigned_date = Column(TIMESTAMP, server_default=func.now())

    student = relationship("User", back_populates="ta_assignments", foreign_keys=[student_id])
    course = relationship("Course", back_populates="ta_assignments")
    scheduler = relationship("User", back_populates="scheduler_assignments", foreign_keys=[scheduler_id])
    admin = relationship("User", back_populates="admin_assignments", foreign_keys=[admin_id])

    reviews = relationship("TAReview", back_populates="ta_assignment", cascade="all, delete-orphan")

class InstructorReviewQuestion(Base):
    __tablename__ = "instructor_review_questions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    question_text = Column(Text, nullable=False)
    question_type = Column(Enum(QuestionType), nullable=False)
    is_required = Column(Boolean, default=True)
    order_index = Column(Integer, nullable=False)
    choices = Column(Text)

class TAReview(Base):
    __tablename__ = "ta_reviews"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True)
    ta_assignment_id = Column(Integer, ForeignKey("ta_assignments.id", ondelete="CASCADE"), nullable=False, index=True)
    reviewer_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=False, index=True)
    action = Column(String(20), nullable=False)
    content = Column(Text)
    review_date = Column(TIMESTAMP, server_default=func.now())
    rating = Column(Integer)  # You may add validation in app code for 1-5
    review_details = Column(JSON)
    created_at = Column(TIMESTAMP, server_default=func.now())

    ta_assignment = relationship("TAAssignment", back_populates="reviews")
    reviewer = relationship("User", back_populates="reviews_written", foreign_keys=[reviewer_id])
    student = relationship("User", back_populates="reviews_received", foreign_keys=[student_id])
    course = relationship("Course", back_populates="ta_reviews")

class StudentApplicationQuestion(Base):
    __tablename__ = "student_application_questions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    question_text = Column(Text, nullable=False)
    question_type = Column(Enum(QuestionType), nullable=False)
    is_required = Column(Boolean, default=True)
    order_index = Column(Integer, nullable=False)
    choices = Column(Text)

    responses = relationship("StudentApplicationResponse", back_populates="question", cascade="all, delete-orphan")

class StudentApplicationResponse(Base):
    __tablename__ = "student_application_responses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    s_question_id = Column(Integer, ForeignKey("student_application_questions.id", ondelete="CASCADE"), nullable=False, index=True)
    student_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    s_responses_details = Column(JSON)
    created_at = Column(TIMESTAMP, server_default=func.now())

    question = relationship("StudentApplicationQuestion", back_populates="responses")
    student = relationship("User", back_populates="student_application_responses")

class Date(Base):
    __tablename__ = "dates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100))
    academic_start = Column(Date)
    academic_end = Column(Date)
    application_start = Column(Date)
    application_end = Column(Date)
    coordinator_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"))

    coordinator = relationship("User")

class StudentProfile(Base):
    __tablename__ = "student_profile"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    ta_experience = Column(JSON)
    skill = Column(JSON)
    course_pref = Column(JSON)
    application_info = Column(JSON)

    user = relationship("User", back_populates="student_profile")

class StudentAvailability(Base):
    __tablename__ = "student_availability"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    day_of_week = Column(Enum(DayOfWeek), nullable=False)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)

    user = relationship("User", back_populates="student_availability")

class ExportLog(Base):
    __tablename__ = "export_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    export_type = Column(Enum(ExportType), nullable=False)
    file_data = Column(LargeBinary, nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.now())
    generated_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"))

    generated_by_user = relationship("User", back_populates="export_logs")

class RoleEnum(enum.Enum):
    student = "student"
    instructor = "instructor"
    scheduler = "scheduler"
    admin = "admin"

class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    cwl = db.Column(db.String(100), unique=True, nullable=True)
