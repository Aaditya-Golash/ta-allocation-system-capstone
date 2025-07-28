from sqlalchemy.schema import CreateTable
from sqlalchemy import create_engine
from app.models import db  # adjust import to your path
from app.models import (
    User, Role, UserRole, Course, CourseSchedule, LabSchedule,
    TARequest, InstructorRequestQuestion, InstructorRequestResponse,
    TAApplication, TAAssignment, InstructorReviewQuestion, TAReview,
    StudentApplicationQuestion, StudentApplicationResponse, Date,
    StudentProfile, StudentAvailability, ExportLog
)

engine = create_engine("mysql+pymysql://test_user:test_password@localhost/ta_allocation_test")
metadata = db.metadata
metadata.bind = engine

all_tables = [
    User.__table__, Role.__table__, UserRole.__table__, Course.__table__,
    CourseSchedule.__table__, LabSchedule.__table__, TARequest.__table__,
    InstructorRequestQuestion.__table__, InstructorRequestResponse.__table__,
    TAApplication.__table__, TAAssignment.__table__, InstructorReviewQuestion.__table__,
    TAReview.__table__, StudentApplicationQuestion.__table__, StudentApplicationResponse.__table__,
    Date.__table__, StudentProfile.__table__, StudentAvailability.__table__,
    ExportLog.__table__
]

with open("schema.sql", "w") as f:
    for table in all_tables:
        ddl = str(CreateTable(table).compile(bind=engine)) + ";\n\n"
        f.write(ddl)
