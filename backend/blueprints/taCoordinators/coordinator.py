from flask import Blueprint, render_template
from app.extensions import db
from app.models import User, Course, TARequest, TAApplication

ta_coordinators_bp = Blueprint('ta_coordinator', __name__, url_prefix='/coordinator')

@ta_coordinators_bp.route('/')
def dashboard():
    return render_template(
        'ta_coordinator_dashboard.html',
        courses=courses,
        applications=applications
    )
