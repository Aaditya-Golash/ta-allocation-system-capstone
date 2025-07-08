from types import SimpleNamespace
from flask import (
    Blueprint, render_template, request,
    redirect, flash, abort, url_for, jsonify
)
from app.models import User, UserRole, Role, Date
from app.backend.blueprints.admin.services import (
    set_term_date, get_dates, manage_term_dates,
    get_users, deactivate_user_account, activate_user_account,
    edit_user_profile, get_courses, remove_courses_info,
    get_applications, remove_applications_info,
    get_requests, remove_requests_info,
    get_assignments, remove_assignments_info,
    get_reviews, remove_reviews_info,
)
from .forms import CreateUserForm
from .services import create_new_user, UserCreationError
from app.extensions import db
from datetime import datetime
from flask_security import auth_required, current_user

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


@admin_bp.before_request
def before_admin_request():
    auth_required('session', 'token')
    if not current_user.has_role('admin'):
        abort(403)


@admin_bp.route('/', methods=['GET'])
def admin_dashboard():
    terms = get_dates()
    return render_template(
        'admin/dashboard.html',
        current_year=datetime.now().year,
        terms=terms
    )


# ============== Courses ==============

@admin_bp.route('/courses/', methods=['GET'])
def admin_courses():
    raw = get_courses(name=request.args.get("query"))
    courses = []
    for c in raw:
        if isinstance(c, dict):
            # ensure both .title and .course_code are available
            c2 = c.copy()
            c2.setdefault('course_code', c2.get('title', ''))
            courses.append(SimpleNamespace(**c2))
        else:
            courses.append(c)
    return render_template(
        'admin/courses.html',
        current_year=datetime.now().year,
        courses=courses
    )

@admin_bp.route('/remove-courses/<int:course_id>', methods=['POST'])
def remove_courses(course_id):
    remove_courses_info(course_id)
    return jsonify(success=True), 200


# ========== Applications ==========

@admin_bp.route('/applications', methods=['GET'])
def admin_applications():
    raw = get_applications(name=request.args.get("query"))
    applications = []
    for a in raw:
        if isinstance(a, dict):
            a2 = a.copy()
            a2.setdefault('course_code', a2.get('title', ''))
            applications.append(SimpleNamespace(**a2))
        else:
            applications.append(a)
    return render_template(
        'admin/applications.html',
        current_year=datetime.now().year,
        applications=applications
    )

@admin_bp.route('/remove-apps/<int:app_id>', methods=['POST'])
def remove_applications(app_id):
    remove_applications_info(app_id)
    return jsonify(success=True), 200


# ======= Requests =======

@admin_bp.route('/requests', methods=['GET'])
def admin_requests():
    raw = get_requests(name=request.args.get("query"))
    ta_requests = [
        SimpleNamespace(**r) if isinstance(r, dict) else r
        for r in raw
    ]
    return render_template(
        'admin/requests.html',
        current_year=datetime.now().year,
        ta_requests=ta_requests
    )

@admin_bp.route('/remove-requests/<int:request_id>', methods=['POST'])
def remove_requests(request_id):
    remove_requests_info(request_id)
    return jsonify(success=True), 200


# ===== Assignments ======

@admin_bp.route('/assignments', methods=['GET'])
def admin_assignments():
    raw = get_assignments(name=request.args.get("query"))
    assignments = [
        SimpleNamespace(**a) if isinstance(a, dict) else a
        for a in raw
    ]
    return render_template(
        'admin/assignments.html',
        current_year=datetime.now().year,
        assignments=assignments
    )

@admin_bp.route('/remove-assignments/<int:assignment_id>', methods=['POST'])
def remove_assignments(assignment_id):
    remove_assignments_info(assignment_id)
    return jsonify(success=True), 200


# ===== Reviews =====

@admin_bp.route('/reviews', methods=['GET'])
def admin_reviews():
    raw = get_reviews(name=request.args.get("query"))
    reviews = [
        SimpleNamespace(**r) if isinstance(r, dict) else r
        for r in raw
    ]
    return render_template(
        'admin/reviews.html',
        current_year=datetime.now().year,
        reviews=reviews
    )

@admin_bp.route('/remove-reviews/<int:review_id>', methods=['POST'])
def remove_reviews(review_id):
    remove_reviews_info(review_id)
    return jsonify(success=True), 200


# ===== User management & Dates (unchanged) =====

@admin_bp.route('/user-accounts', methods=['GET'])
def admin_user_accounts():
    users = get_users(
        role=request.args.get("role"),
        name=request.args.get("query")
    )
    return render_template(
        'admin/user-accounts.html',
        current_year=datetime.now().year,
        users=users
    )

@admin_bp.route('/create', methods=['GET', 'POST'])
def create_user():
    form = CreateUserForm(submit_label='Create User')
    if form.validate_on_submit():
        try:
            kwargs = {
                'firstname': form.firstname.data,
                'lastname': form.lastname.data,
                'email': form.email.data,
                'password': form.password.data,
                'role': form.role.data
            }
            if form.role.data == '1':
                kwargs.update({
                    'student_number': form.student_number.data,
                    'student_program': form.student_program.data,
                    'student_year': form.student_year.data
                })
            new_user = create_new_user(**kwargs)
            flash(f"User '{new_user.firstname} {new_user.lastname}' created successfully.", "success")
            return redirect(url_for('admin.admin_user_accounts'))
        except UserCreationError as e:
            flash(str(e), "danger")
    return render_template('admin/create_user.html', form=form)

@admin_bp.route('/deactivate/<int:user_id>', methods=['POST'])
def deactivate_user(user_id):
    deactivate_user_account(user_id)
    return jsonify(success=True), 200

@admin_bp.route('/activate/<int:user_id>', methods=['POST'])
def activate_user(user_id):
    activate_user_account(user_id)
    return jsonify(success=True), 200

@admin_bp.route('/user/<int:user_id>/edit', methods=['GET', 'POST'])
def edit_user(user_id):
    form = CreateUserForm(submit_label='Update User')
    user = User.query.get_or_404(user_id)
    if request.method == 'GET':
        form.firstname.data = user.firstname
        form.lastname.data = user.lastname
        form.email.data = user.email
        ur = UserRole.query.filter_by(user_id=user_id).first()
        form.role.data = str(ur.role_id)
        role = Role.query.get(ur.role_id)
        if role.name == 'student':
            form.student_number.data = user.student_number
            form.student_program.data = user.student_program
            form.student_year.data = str(user.student_year)
    if form.validate_on_submit():
        try:
            kwargs = {
                'firstname': form.firstname.data,
                'lastname': form.lastname.data,
                'email': form.email.data,
                'password': form.password.data,
                'role': form.role.data
            }
            if form.role.data == '1':
                kwargs.update({
                    'student_number': form.student_number.data,
                    'student_program': form.student_program.data,
                    'student_year': form.student_year.data
                })
            edit_user_profile(user.id, **kwargs)
            flash(f"User '{user.firstname} {user.lastname}' updated successfully.", "success")
            return redirect(url_for('admin.admin_user_accounts'))
        except UserCreationError as e:
            flash(str(e), "danger")
    return render_template('admin/edit_user.html', form=form, role=form.role.data)

@admin_bp.route("/term-dates", methods=["GET", "POST"])
def term_dates():
    if request.method == "POST":
        success, message = set_term_date(request.form)
        flash(message, "success" if success else "danger")
        return redirect(url_for("admin.admin_dashboard"))
    terms = get_dates()
    return render_template(
        'admin/dashboard.html',
        current_year=datetime.now().year,
        terms=terms
    )

@admin_bp.route("/manage-term", methods=["POST"])
def manage_term():
    term_id = request.form.get("term_id")
    term = manage_term_dates(term_id)
    if term is None:
        abort(404)
    status = 'activated' if term.is_active else 'deactivated'
    flash(f"Term: {term.name} {status} successfully.", "success")
    terms = get_dates()
    return render_template(
        'admin/dashboard.html',
        current_year=datetime.now().year,
        terms=terms
    )