from app.extensions import db
from flask import flash, abort
import secrets
from app.models import (User, UserRole, Role, Course, TAApplication, TARequest, TAAssignment, TAReview, Date, LabSchedule, InstructorRequestResponse)
from flask_security.utils import hash_password
from sqlalchemy.orm import aliased
from sqlalchemy import or_
from datetime import datetime



def get_assignments(course_id):
    assignments = db.session.query(TAAssignment).filter_by(course_id=course_id).all()
    return assignments

def get_courses(instructor_id):
    courses = db.session.query(Course).filter_by(id=instructor_id).all()
    return courses

def get_lab_schedule(course_id):
    lab_schedule = db.session.query(LabSchedule).filter_by(course_id=course_id).all()
    return lab_schedule

def get_requests(instructor_id):
    requests = db.session.query(TARequest).filter_by(instructor_id=instructor_id).all()
    return requests

def get_assigned_tas(assignments):
    return [
        User.query.get(a.student_id) or None
        for a in assignments
    ]

def get_latest_request(course, instructor_id):
    return (TARequest
            .query
            .filter_by(course_id=course.id, instructor_id=instructor_id)
            .order_by(TARequest.id.desc())
            .first()
    )

def get_latest_response(request_id):
    return (InstructorRequestResponse
            .query
            .filter_by(request_id=request_id)
            .order_by(InstructorRequestResponse.id.desc())
            .first()
    )