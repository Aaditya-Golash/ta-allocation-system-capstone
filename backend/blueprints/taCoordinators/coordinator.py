from flask import Blueprint, render_template
from app.extensions import db
from app.models import User, Course, TARequest, TAApplication

ta_coordinators_bp = Blueprint('ta_coordinator', __name__, url_prefix='/coordinator')

@ta_coordinators_bp.route('/')
def dashboard():
    courses = (
        db.session.query(Course, User, TARequest)
        .join(User, Course.instructor_id == User.id)
        .outerjoin(TARequest, TARequest.course_id == Course.id)
        .all()
    )

    applications = (
        db.session.query(TAApplication, User, Course)
        .join(User, TAApplication.student_id == User.id)
        .join(Course, TAApplication.course_id == Course.id)
        .all()
    )

    return render_template(
        'ta_coordinator_dashboard.html',
        courses=courses,
        applications=applications
    )
