from flask import Blueprint, render_template, request, redirect, url_for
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

    no_applications_count = (
        db.session.query(Course)
        .outerjoin(TAApplication, TAApplication.course_id == Course.id)
        .filter(TAApplication.id.is_(None))
        .count()
    )

    declined_applications_count = (
        db.session.query(TAApplication)
        .filter(TAApplication.status == 'Rejected')
        .count()
    )

    return render_template(
        'ta_coordinator_dashboard.html',
        courses=courses,
        applications=applications,
        no_applications_count=no_applications_count,
        declined_applications_count=declined_applications_count
    )


@ta_coordinators_bp.route('/assignments/<int:course_id>')
def view_assignment(course_id):
    return render_template('coordinator/assignment_details.html', course_id=course_id)

@ta_coordinators_bp.route('/request/<int:course_id>')
def request_details(course_id):
    course = Course.query.get_or_404(course_id)
    instructor = User.query.get(course.instructor_id)
    request_record = TARequest.query.filter_by(course_id=course_id).first()

    return render_template(
        'coordinator/request_details.html',
        course=course,
        instructor=instructor,
        request=request_record
    )


@ta_coordinators_bp.route('/applications/<int:application_id>')
def view_application(application_id):
    result = (
        db.session.query(TAApplication, User, Course)
        .join(User, TAApplication.student_id == User.id)
        .join(Course, TAApplication.course_id == Course.id)
        .filter(TAApplication.id == application_id)
        .first()
    )

    if not result:
        return "Application not found", 404

    application, applicant, course = result

    student_applications = (
        db.session.query(TAApplication, Course)
        .join(Course, TAApplication.course_id == Course.id)
        .filter(TAApplication.student_id == applicant.id)
        .all()
    )

    return render_template(
        'coordinator/application_details.html',
        application=application,
        applicant=applicant,
        course=course,
        student_applications=student_applications
    )

@ta_coordinators_bp.route('/applications/<int:application_id>/delete', methods=['POST'])
def delete_application(application_id):
    application = TAApplication.query.get_or_404(application_id)

    db.session.delete(application)
    db.session.commit()

    if request.args.get("current") == "true":
        return redirect(url_for('ta_coordinator.dashboard'))

    return redirect(url_for('ta_coordinator.view_application', application_id=request.args.get("return_to")))

@ta_coordinators_bp.route('/request/course/<int:course_id>/delete', methods=['POST'])
def delete_full_request(course_id):
    applications = TAApplication.query.filter_by(course_id=course_id).all()
    for app in applications:
        db.session.delete(app)
    db.session.commit() 

    course_record = Course.query.get_or_404(course_id)
    db.session.delete(course_record)
    db.session.commit()

    return redirect(url_for('ta_coordinator.dashboard'))


@ta_coordinators_bp.route('/issue_board')
def issue_board():
    return render_template('coordinator/issue_board.html')
