from sqlalchemy import (
    Column, Integer, String, Boolean, Enum, ForeignKey,
    Date as SA_Date, Time, Text,
    TIMESTAMP, JSON, LargeBinary, UniqueConstraint, Index
)
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.mysql import MEDIUMBLOB
import enum
from sqlalchemy.sql import func
from app.extensions import db
from flask_security import UserMixin, RoleMixin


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
    Withdrawn = 'Withdrawn'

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

class ActionType(enum.Enum):
    NEW_USER = "Account Created"
    LOGIN = "Logged In"
    ACTIVATE = "Account Activated"
    DEACTIVATE = "Account Deactivated"
    UPDATE_ACCOUNT = "Account Updated" 
    REQUEST = "TA Request Created"
    UPDATE_REQUEST = "TA Request Updated"
    PROFILE_UPDATE = "Student Profile Updated"
    APPLICATION = "TA Application Submitted"
    WITHDRAW = "TA Application Withdrawn"
    ASSIGNMENT = "TA Allocated"
    ACCEPT_OFFER = "TA Offer Accepted"
    DECLINE = "TA Offer Declined"


    
class User(db.Model, UserMixin):
    __tablename__ = "users"

    id                    = Column(Integer, primary_key=True, autoincrement=True)
    email                 = Column(String(100), unique=True, nullable=False)
    firstname             = Column(String(100), nullable=False)
    lastname              = Column(String(100), nullable=False)
    password              = Column(String(255), nullable=False)
    student_number        = Column(String(20))
    student_program       = Column(String(100))
    student_year          = Column(Integer)
    profile_picture_data  = Column(LargeBinary().with_variant(MEDIUMBLOB, "mysql"), nullable=True)
    theme                 = Column(String(10), default='Light', nullable=False)
    created_at            = Column(TIMESTAMP, server_default=func.now())
    active                = Column(Boolean, default=True)
    fs_uniquifier         = Column(String(64), unique=True, nullable=False)

    # Relationships
    roles                 = relationship("Role", secondary="user_roles", back_populates="users")
    courses_instructing   = relationship("Course", foreign_keys="Course.instructor_id", back_populates="instructor")
    courses_coordinating  = relationship("Course", foreign_keys="Course.coordinator_id", back_populates="coordinator")

    ta_requests           = relationship("TARequest", back_populates="instructor", foreign_keys="TARequest.instructor_id")
    ta_applications       = relationship("TAApplication", back_populates="student", foreign_keys="TAApplication.student_id")
    ta_assignments        = relationship("TAAssignment", back_populates="student", foreign_keys="TAAssignment.student_id")

    scheduler_assignments = relationship("TAAssignment", back_populates="scheduler", foreign_keys="TAAssignment.scheduler_id")
    admin_assignments     = relationship("TAAssignment", back_populates="admin", foreign_keys="TAAssignment.admin_id")

    reviews_written       = relationship("TAReview", back_populates="reviewer", foreign_keys="TAReview.reviewer_id")
    reviews_received      = relationship("TAReview", back_populates="student", foreign_keys="TAReview.student_id")

    student_application_responses = relationship("StudentApplicationResponse", back_populates="student")
    student_profile       = relationship("StudentProfile", uselist=False, back_populates="user")
    student_availability  = relationship("StudentAvailability", back_populates="user")

    export_logs           = relationship("ExportLog", back_populates="generated_by_user")
    audit_logs            = relationship("AuditLog", back_populates="generated_by_user")


    notifications = relationship(
        "Notification",
        back_populates="user",
        order_by="Notification.created_at.desc()",
        cascade="all, delete-orphan"
    )

    notifications = relationship(
        "Notification",
        back_populates="user",
        order_by="Notification.created_at.desc()",
        cascade="all, delete-orphan"
    )

class Role(db.Model, RoleMixin):
    __tablename__ = "roles"

    id    = Column(Integer, primary_key=True, autoincrement=True)
    name  = Column(String(50), unique=True, nullable=False)
    users = relationship("User", secondary="user_roles", back_populates="roles")


class UserRole(db.Model):
    __tablename__ = "user_roles"

    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    role_id = Column(Integer, ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True)
    created_at = Column(TIMESTAMP, server_default=func.now())

    Index('ix_user_roles_user_id', 'user_id')
    Index('ix_user_roles_role_id', 'role_id')


class StudentDepartmentPreference(db.Model):
    __tablename__ = 'student_department_preferences'

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    department_code = db.Column(db.String(10), nullable=False)
    rank = db.Column(db.Integer, nullable=False)

    student = db.relationship('User', backref='department_preferences')


class Course(db.Model):
    __tablename__ = "courses"
    __table_args__ = (UniqueConstraint("course_code", "term", "section", name="uix_course_term_section"),)

    id             = Column(Integer, primary_key=True, autoincrement=True)
    course_code    = Column(String(100), nullable=False)
    title          = Column(String(255))
    section        = Column(String(10), nullable=False)
    term           = Column(String(50))
    instructor_id  = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), index=True)
    category       = Column(String(50))
    coordinator_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"))
    is_active      = Column(Boolean, default=True)

    instructor     = relationship("User", foreign_keys=[instructor_id], back_populates="courses_instructing")
    coordinator    = relationship("User", foreign_keys=[coordinator_id], back_populates="courses_coordinating")

    schedules      = relationship("CourseSchedule", back_populates="course", cascade="all, delete-orphan")
    lab_schedules  = relationship("LabSchedule", back_populates="course", cascade="all, delete-orphan")

    ta_requests    = relationship("TARequest", back_populates="course")
    ta_applications= relationship("TAApplication", back_populates="course")
    ta_assignments = relationship("TAAssignment", back_populates="course")
    ta_reviews     = relationship("TAReview", back_populates="course")
    
    term           = Column(String(10), ForeignKey('terms.code'))
    term_obj       = relationship("Term", back_populates="courses")


class CourseSchedule(db.Model):
    __tablename__ = "course_schedule"

    id         = Column(Integer, primary_key=True, autoincrement=True)
    course_id  = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True)
    day_of_week= Column(Enum(DayOfWeek), nullable=False)
    start_time = Column(Time, nullable=False)
    end_time   = Column(Time, nullable=False)

    course     = relationship("Course", back_populates="schedules")


class LabSchedule(db.Model):
    __tablename__ = "lab_schedule"

    id = Column(Integer, primary_key=True, autoincrement=True)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True)
    section = Column(String(10), nullable=False)
    day_of_week = Column(Enum(DayOfWeek), nullable=False)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    
    # Field from develop branch
    term_code = db.Column(db.String(10), db.ForeignKey("terms.code"), nullable=False)
    term = db.relationship("Term", backref="lab_schedules")

    # Field from backend-feature_student_portal branch
    course = relationship("Course", back_populates="lab_schedules")


class StudentSchedule(db.Model):
    __tablename__ = 'student_schedule'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    day_of_week = db.Column(db.String(15), nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)

class TARequest(db.Model):
    __tablename__ = "ta_requests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    instructor_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), index=True)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True)
    status = Column(Enum(TARequestStatus), default=TARequestStatus.Pending)
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())
    is_active = Column(Boolean, default=True)
    application_deadline = Column(SA_Date, nullable=True, index=True)

    instructor   = relationship("User", back_populates="ta_requests")
    course       = relationship("Course", back_populates="ta_requests")

    request_responses = relationship(
        "InstructorRequestResponse",
        back_populates="ta_request",
        cascade="all, delete-orphan"
    )


class InstructorRequestQuestion(db.Model):
    __tablename__ = "instructor_request_questions"

    id            = Column(Integer, primary_key=True, autoincrement=True)
    question_text = Column(Text, nullable=False)
    question_type = Column(Enum(QuestionType), nullable=False)
    is_required   = Column(Boolean, default=True)
    order_index   = Column(Integer, nullable=False)
    choices       = Column(Text)

    responses     = relationship(
        "InstructorRequestResponse", back_populates="question", cascade="all, delete-orphan"
    )


class InstructorRequestResponse(db.Model):
    __tablename__ = "instructor_request_responses"

    id                 = Column(Integer, primary_key=True, autoincrement=True)
    request_id         = Column(Integer, ForeignKey("ta_requests.id", ondelete="CASCADE"), nullable=False, index=True)
    r_question_id      = Column(Integer, ForeignKey("instructor_request_questions.id", ondelete="CASCADE"), nullable=False, index=True)
    r_responses_details= Column(JSON)
    created_at         = Column(TIMESTAMP, server_default=func.now())
    updated_at         = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    ta_request         = relationship("TARequest", back_populates="request_responses")
    question           = relationship("InstructorRequestQuestion", back_populates="responses")


class TAApplication(db.Model):
    __tablename__ = "ta_applications"

    id               = Column(Integer, primary_key=True, autoincrement=True)
    student_id       = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    course_id        = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True)
    application_date = Column(TIMESTAMP, server_default=func.now())
    status           = Column(Enum(ApplicationStatus), default=ApplicationStatus.Pending)
    is_active        = Column(Boolean, default=True)

    # — capture build-profile data at apply time
    first_pref       = Column(String(16))
    second_pref      = Column(String(16))
    third_pref       = Column(String(16))
    availability     = Column(JSON)
    position_type    = Column(String(32))
    term_applying    = Column(String(32))
    hours_per_week   = Column(Integer)

    student          = relationship("User", back_populates="ta_applications")
    course           = relationship("Course", back_populates="ta_applications")


class TAAssignment(db.Model):
    __tablename__ = "ta_assignments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True)
    scheduler_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), index=True)
    admin_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), index=True)
    staff_email = Column(String(100), nullable=False)

    # Dates
    assignment_start_date = Column(SA_Date, nullable=False)  # Changed from SA_Date for consistency
    assignment_end_date = Column(SA_Date, nullable=False)

    lab_section = Column(String(50))
    is_active = Column(Boolean, default=True)
    auto_expire = Column(Boolean, default=False)
    expired_by_admin = Column(Boolean, default=False)
    status = Column(Enum(AssignmentStatus), default=AssignmentStatus.Pending)
    assigned_date = Column(TIMESTAMP, server_default=func.now())

    # Fields from develop
    assigned_day = Column(db.Integer)
    assigned_hour = Column(db.Integer)

    # Relationships
    student = relationship("User", back_populates="ta_assignments", foreign_keys=[student_id])
    course = relationship("Course", back_populates="ta_assignments")
    scheduler = relationship("User", back_populates="scheduler_assignments", foreign_keys=[scheduler_id])
    admin = relationship("User", back_populates="admin_assignments", foreign_keys=[admin_id])
    reviews = relationship("TAReview", back_populates="ta_assignment", cascade="all, delete-orphan")


class InstructorReviewQuestion(db.Model):
    __tablename__ = "instructor_review_questions"

    id            = Column(Integer, primary_key=True, autoincrement=True)
    question_text = Column(Text, nullable=False)
    question_type = Column(Enum(QuestionType), nullable=False)
    is_required   = Column(Boolean, default=True)
    order_index   = Column(Integer, nullable=False)
    choices       = Column(Text)


class TAReview(db.Model):
    __tablename__ = "ta_reviews"

    id               = Column(Integer, primary_key=True, autoincrement=True)
    student_id       = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    course_id        = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True)
    ta_assignment_id = Column(Integer, ForeignKey("ta_assignments.id", ondelete="CASCADE"), nullable=False, index=True)
    reviewer_id      = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    action           = Column(String(20), nullable=False)
    content          = Column(Text)
    review_date      = Column(TIMESTAMP, server_default=func.now())
    rating           = Column(Integer)  # You may add validation in app code for 1-5
    review_details   = Column(JSON)
    created_at       = Column(TIMESTAMP, server_default=func.now())
    is_active        = Column(Boolean, default=True)

    ta_assignment    = relationship("TAAssignment", back_populates="reviews")
    reviewer         = relationship("User", back_populates="reviews_written", foreign_keys=[reviewer_id])
    student          = relationship("User", back_populates="reviews_received", foreign_keys=[student_id])
    course           = relationship("Course", back_populates="ta_reviews")


class StudentApplicationQuestion(db.Model):
    __tablename__ = "student_application_questions"

    id            = Column(Integer, primary_key=True, autoincrement=True)
    question_text = Column(Text, nullable=False)
    question_type = Column(Enum(QuestionType), nullable=False)
    is_required   = Column(Boolean, default=True)
    order_index   = Column(Integer, nullable=False)
    choices       = Column(Text)

    responses     = relationship("StudentApplicationResponse", back_populates="question", cascade="all, delete-orphan")


class StudentApplicationResponse(db.Model):
    __tablename__ = "student_application_responses"

    id                 = Column(Integer, primary_key=True, autoincrement=True)
    s_question_id      = Column(Integer, ForeignKey("student_application_questions.id", ondelete="CASCADE"), nullable=False, index=True)
    student_id         = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    s_responses_details= Column(JSON)
    created_at         = Column(TIMESTAMP, server_default=func.now())

    question           = relationship("StudentApplicationQuestion", back_populates="responses")
    student            = relationship("User", back_populates="student_application_responses")


class Date(db.Model):
    __tablename__ = "dates"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100))
    session = Column(String(50))
    year = Column(Integer)
    term = Column(String(50))
    academic_start = Column(SA_Date)  # Use SA_Date
    academic_end = Column(SA_Date)
    application_start = Column(SA_Date)
    application_end = Column(SA_Date)
    ta_request_start = Column(SA_Date)
    ta_request_end = Column(SA_Date)
    coordinator_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"))
    is_active = Column(Boolean, default=True)

    coordinator = relationship("User")
    __table_args__ = (
        UniqueConstraint('year', 'session', 'term', name='uq_year_session_term'),
    )




class StudentProfile(db.Model):
    __tablename__ = "student_profile"

    id                   = Column(Integer, primary_key=True, autoincrement=True)
    user_id              = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    # Personal & Academic Information

    name             = Column(String(128), nullable=False, default='')
    student_number   = Column(String(20),  nullable=False, default='')
    employee_id          = Column(String(32))
    year_of_study    = Column(String(16),  nullable=False, default='')
    program          = Column(String(128), nullable=False, default='')
    degree           = Column(String(32),  nullable=False, default='')
    faculty          = Column(String(64),  nullable=False, default='')


    # Experience & Skills
    ta_experience        = Column(JSON, default={})
    skill                = Column(JSON, default=[])

    # Ranked Preferences & Application Info
    course_pref          = Column(JSON, default={})
    application_info     = Column(JSON, default={})

    # Final Exam Availability
    final_exam_avail     = Column(String(32))
    exam_details         = Column(Text)

    # Weekly availability JSON (to back the “availability_data” field in the form)
    availability         = Column(JSON, default={})

    # Transcript Upload
    transcript_filename  = Column(String(256))

    # Timestamps
    updated_at           = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    user                 = relationship("User", back_populates="student_profile")
    
    def is_complete(self):
        """
        Returns True only if all required fields have been filled in.
        """
        # Trim strings to catch fields filled with only whitespace
        name    = (self.name or "").strip()
        student = (self.student_number or "").strip()
        year    = self.year_of_study
        prog    = (self.program or "").strip()
        degree  = self.degree
        faculty = self.faculty

        # Pull preferences out of the JSON blob
        prefs  = self.course_pref or {}
        first  = prefs.get("first_preference")
        second = prefs.get("second_preference")
        third  = prefs.get("third_preference")

        # Availability should be a non-empty JSON object/array
        avail = bool(self.availability)

        required = [
            name, student, year, prog, degree, faculty,
            first, second, third, avail
        ]
        return all(required)


class StudentAvailability(db.Model):
    __tablename__ = "student_availability"

    id           = Column(Integer, primary_key=True, autoincrement=True)
    user_id      = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    day_of_week  = Column(Enum(DayOfWeek), nullable=False)
    start_time   = Column(Time, nullable=False)
    end_time     = Column(Time, nullable=False)

    user         = relationship("User", back_populates="student_availability")


class ExportLog(db.Model):
    __tablename__ = "export_logs"

    id            = Column(Integer, primary_key=True, autoincrement=True)
    export_type   = Column(Enum(ExportType), nullable=False)
    file_data     = Column(LargeBinary, nullable=False)
    created_at    = Column(TIMESTAMP, server_default=func.now())
    generated_by  = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"))

    generated_by_user = relationship("User", back_populates="export_logs")


class AuditLog(db.Model):
    __tablename__ = "audit_logs"

    id            = Column(Integer, primary_key=True, autoincrement=True)
    timestamp     = Column(TIMESTAMP, server_default=func.now())
    user_id       = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"))
    action_type   = Column(Enum(ActionType), nullable=False)
    description   = Column(String(255))

    generated_by_user = relationship("User", back_populates="audit_logs", foreign_keys=[user_id])


class Term(db.Model):
    __tablename__ = 'terms'

    code = db.Column(db.String(10), primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    # use the aliased SQLAlchemy Date type
    start_date = Column(SA_Date, nullable=False)
    end_date   = Column(SA_Date, nullable=False)
    is_active  = db.Column(db.Boolean, default=True)

    # One-to-many relationship with Course
    courses = db.relationship("Course", back_populates="term_obj")

class Notification(db.Model):
    __tablename__ = "notifications"

    id         = db.Column(Integer, primary_key=True, autoincrement=True)
    user_id    = db.Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    message    = db.Column(String(255), nullable=False)
    url        = db.Column(String(255))
    created_at = db.Column(TIMESTAMP, server_default=func.now(), nullable=False)
    is_read    = db.Column(Boolean, default=False, nullable=False)

    user = relationship("User", back_populates="notifications")

