from flask import Blueprint, render_template, request, redirect, flash
from app.models import User
from app.backend.blueprints.admin.services import ( get_users, deactivate_user_account, activate_user_account,
                                                    edit_user_profile, 
                                                   get_courses, remove_courses_info,get_applications,
                                                   remove_applications_info, get_requests, remove_requests_info,
                                                   get_assignments, remove_assignments_info, get_reviews, remove_reviews_info)
from .forms import CreateUserForm
from .services import create_new_user, UserCreationError
from app.extensions import db
from datetime import datetime, timezone


admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


@admin_bp.route('/')
def index():
    return


@admin_bp.route('/admin-dashboard')
def admin_dashboard():
    return render_template(
        'admin-dashboard.html',
        current_year=datetime.now(timezone.utc)
    )

# ==============Users==============

@admin_bp.route('/admin-user-accounts', methods=['GET', 'POST'])
def admin_user_accounts():
    role = request.args.get("role")
    name = request.args.get("query")

    users = get_users(role=role, name=name)

    return render_template(
        'admin-user-accounts.html',
        current_year=datetime.now(timezone.utc),
        users=users
    )
@admin_bp.route('/create', methods=['GET', 'POST'])
def create_user():
    form = CreateUserForm()

    if form.validate_on_submit():
        try:
            new_user = create_new_user(
                firstname = form.firstname.data,
                lastname = form.lastname.data,
                email = form.email.data,
                password = form.password.data,
                # role = form.role.data
            )
            flash(f"User '{new_user.firstname} {new_user.lastname}' created successfully.", "success")
            return redirect('/admin')
        except UserCreationError as e:
            flash(str(e), "danger")
            pass
    return render_template('createuser.html', form=form)


@admin_bp.route('/deactivate/<int:user_id>', methods=['POST'])
def deactivate_user(user_id):
    users, firstname, lastname = deactivate_user_account(user_id)
    flash(f"User '{firstname} {lastname}' deactivated successfully.", "success")
    return render_template(
        'admin-user-accounts.html',
        current_year=datetime.now(timezone.utc),
        users=users
    )


@admin_bp.route('/activate/<int:user_id>', methods=['POST'])
def activate_user(user_id):
    users, firstname, lastname = activate_user_account(user_id)
    flash(f"User '{firstname} {lastname}' activated successfully.", "success")
    return render_template(
        'admin-user-accounts.html',
        current_year=datetime.now(timezone.utc),
        users=users
    )


@admin_bp.route('/user/<int:user_id>')
def view_user(user_id):
    user = db.session.get(User, user_id)
    return render_template('profile.html', user=user, editable=False)


@admin_bp.route('/user/<int:user_id>/edit', methods=['GET', 'POST'])
def edit_user(user_id):
    user = db.session.get(User, user_id)
    if request.method == 'POST':
        edit_user_profile(user_id, request.form)
        return redirect(f'/admin/user/{user_id}')
    return render_template('profile.html', user=user, editable=True)

# ==========Courses==========

@admin_bp.route('/admin-courses/', methods=['GET', 'POST'])
def admin_courses():
    name = request.args.get("query")
    courses = get_courses(name=name)
    return render_template(
        'admin-courses.html',
        current_year=datetime.now(timezone.utc),
        courses=courses
    )

@admin_bp.route('/remove-courses/<int:course_id>', methods=['POST'])
def remove_courses(course_id):
    courses, course_code, title = remove_courses_info(course_id)
    flash(f"Course '{course_code} {title}' removed successfully.", "success")
    return render_template(
        'admin-courses.html',
        current_year=datetime.now(timezone.utc),
        courses=courses
    )

# ==============Applications==============

@admin_bp.route('/admin-applications', methods=['GET', 'POST'])
def admin_applications():
    name = request.args.get("query")
    applications = get_applications(name=name)
    return render_template(
        'admin-applications.html',
        current_year=datetime.now(timezone.utc),
        applications = applications
    )

@admin_bp.route('/remove-apps/<int:app_id>', methods=['POST'])
def remove_applications(app_id):
    applications = remove_applications_info(app_id)
    flash(f"Application ID: {app_id} removed successfully.", "success")
    return render_template(
        'admin-applications.html',
        current_year=datetime.now(timezone.utc),
        applications=applications
    )

# ==============Requests==============

@admin_bp.route('/admin-requests', methods=['GET', 'POST'])
def admin_requests():
    name = request.args.get("query")
    ta_requests = get_requests(name=name)
    return render_template(
        'admin-requests.html',
        current_year=datetime.now(timezone.utc),
        ta_requests = ta_requests
    )

@admin_bp.route('/remove-requests/<int:request_id>', methods=['POST'])
def remove_requests(request_id):
    ta_requests = remove_requests_info(request_id)
    flash(f"Request ID: {request_id} removed successfully.", "success")
    return render_template(
        'admin-requests.html',
        current_year=datetime.now(timezone.utc),
        ta_requests = ta_requests
    )

# ==============Assignments==============

@admin_bp.route('/admin-assignments', methods=['GET', 'POST'])
def admin_assignments():
    name = request.args.get("query")
    assignments = get_assignments(name=name)
    return render_template(
        'admin-assignments.html',
        current_year=datetime.now(timezone.utc),
        assignments = assignments
    )

@admin_bp.route('/remove-assignments/<int:assignment_id>', methods=['POST'])
def remove_assignments(assignment_id):
    assignments = remove_assignments_info(assignment_id)
    flash(f"Assignment ID: {assignment_id} removed successfully.", "success")
    return render_template(
        'admin-assignments.html',
        current_year=datetime.now(timezone.utc),
        assignments = assignments
    )

# ==============Reviews==============

@admin_bp.route('/admin-reviews', methods=['GET', 'POST'])
def admin_reviews():
    name = request.args.get("query")
    reviews = get_reviews(name=name)
    return render_template(
        'admin-reviews.html',
        current_year=datetime.now(timezone.utc),
        reviews = reviews
    )

@admin_bp.route('/remove-reviews/<int:review_id>', methods=['POST'])
def remove_reviews(review_id):
    reviews = remove_reviews_info(review_id)
    flash(f"Review ID: {review_id} removed successfully.", "success")
    return render_template(
        'admin-reviews.html',
        current_year=datetime.now(timezone.utc),
        reviews = reviews
    )