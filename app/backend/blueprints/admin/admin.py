from flask import Blueprint, render_template, request, redirect, flash, url_for, session, abort, request
from app.models import User, UserRole, Role, AuditLog, ActionType
from app.backend.blueprints.admin.services import ( search_logs, set_term_date, get_dates, manage_term_dates,
                                                   get_users, deactivate_user_account, activate_user_account, edit_user_profile, 
                                                   get_courses, remove_courses_info,get_applications,
                                                   remove_applications_info, get_requests, remove_requests_info,
                                                   get_assignments, remove_assignments_info, get_reviews, remove_reviews_info)
from .forms import CreateUserForm
from .services import (
    create_new_user,
    UserCreationError,
    get_course_allocations,
    get_student_assignments,
    get_hours_summary,
    get_unfilled_courses_count,    
    get_overbooked_students_count  
)
from io import BytesIO
from flask import Response
from app.extensions import db
from datetime import datetime, timezone
from flask_security import auth_required, current_user
from sqlalchemy.orm import joinedload


admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

# This function runs before any view is run in the blueprint. Ensures login and the required role
# TODO alter this to land to specific error pages
@admin_bp.before_request
def before_admin_request():
    auth_required('session', 'token')

    if not current_user.has_role('admin'):
        abort(403)
    else:
        session['current_role'] = 'admin'


@admin_bp.route('/', methods=["GET", "POST"])
def admin_dashboard():
    terms = get_dates()
    logs = AuditLog.query.order_by(AuditLog.timestamp.desc())

    if request.method == "POST":
        query = request.form.get("query", None).strip()
        action_label = request.form.get("action_label", "All Actions")
        date_from = request.form.get("date_from") or None
        date_to = request.form.get("date_to") or None

        if date_from:
            date_from = datetime.strptime(date_from, "%Y-%m-%d")
        if date_to:
            date_to = datetime.strptime(date_to, "%Y-%m-%d")
            date_to = date_to.replace(hour=23, minute=59, second=59)

        logs = search_logs(query=query, date_from=date_from, date_to=date_to, action_label=action_label)

    return render_template(
        'admin/dashboard.html',
        current_year=datetime.now().year,
        terms=terms,
        audit_logs=logs
    )

# ==============Audit Log==============

def log_action(user_id=None, timestamp=None,  action_type=None, description=None):
    audit = AuditLog(
        user_id=user_id,
        timestamp=timestamp,
        action_type=action_type,
        description=description,
    )
    db.session.add(audit)
    db.session.commit()


# ==============Dates==============

@admin_bp.route("/dates", methods=["GET", "POST"])
def admin_dates():
    terms = get_dates()
    has_admin_role = False
    current_user_roles = UserRole.query.filter_by(user_id=current_user.id).all()
    role_ids = [ur.role_id for ur in current_user_roles]
    if 4 in role_ids:
        has_admin_role = True

    return render_template(
        "/setting_dates.html",
        current_year=datetime.now().year,
        terms=terms,
        has_admin_role=has_admin_role
    )


@admin_bp.route("/term-dates", methods=["GET", "POST"])
def term_dates():
    if request.method == "POST":
        success, message = set_term_date(request.form)
        flash(message, "success" if success else "danger")
        return redirect(url_for('admin.admin_dates'))

    terms = get_dates()
    has_admin_role = False
    current_user_roles = UserRole.query.filter_by(user_id=current_user.id).all()
    role_ids = [ur.role_id for ur in current_user_roles]
    if 4 in role_ids:
        has_admin_role = True

    return render_template(
        "/setting_dates.html",
        current_year=datetime.now().year,
        terms=terms,
        has_admin_role=has_admin_role
    )

@admin_bp.route("/manage-term", methods=["GET", "POST"])
def manage_term():
    term_id = request.form.get("term_id")
    term = manage_term_dates(term_id)
    status = 'activated' if term.is_active else 'deactivated'    
    flash(f"Term: {term.name} {status} successfully.", "success")
    return redirect(url_for('admin.admin_dates'))

# ==============Users==============

@admin_bp.route('/user-accounts', methods=['GET', 'POST'])
def admin_user_accounts():
    role = request.args.get("role")
    name = request.args.get("query")

    try:
        users = get_users(role=role, name=name)
    except Exception as e:
        flash(f"Error retrieving users: {str(e)}", "error")
        users = []  # Return empty list as fallback

    return render_template(
        'admin/user-accounts.html',
        current_year=datetime.now().year,
        users=users,
        current_user_id=current_user.id,
    )


@admin_bp.route('/create', methods=['GET', 'POST'])
def create_user():
    form = CreateUserForm(submit_label='Create User')
    selected_roles = [
        int(value) for key, value in request.form.items()
        if key.startswith("roles-") and key.endswith("-role") and value.isdigit()
    ]

    if form.validate_on_submit():
        if not selected_roles:
            flash("Please assign at least one role to the user.", "error")
            return render_template("admin/create_user.html", form=form, selected_roles=[])

        try:
            kwargs = {
                'firstname': form.firstname.data,
                'lastname': form.lastname.data,
                'email': form.email.data,
                'password': form.password.data,
                'selected_roles': selected_roles
            }

            if 1 in selected_roles:
                kwargs.update({
                    'student_number': form.student_number.data,
                    'student_program': form.student_program.data,
                    'student_year': form.student_year.data
                })

            new_user, role = create_new_user(**kwargs)
            
            flash(f"User '{new_user.firstname} {new_user.lastname}' created successfully.", "success")
            log_action(
                current_user.id,
                datetime.now(),
                ActionType.NEW_USER,
                f"Admin created user \"ID{new_user.id}: {new_user.firstname} {new_user.lastname}\" with user type: {role}."
            )
            return redirect(url_for('admin.admin_user_accounts'))
        except UserCreationError as e:
            flash(str(e), "danger")
            return redirect(url_for('admin.admin_user_accounts'))

    return render_template('admin/create_user.html', form=form, selected_roles=selected_roles)


@admin_bp.route('/user/<int:user_id>/edit', methods=['GET', 'POST'])
def edit_user(user_id):
    user = User.query.get_or_404(user_id)
    form = CreateUserForm(user_id=user.id, submit_label='Update User')
    selected_roles = [
        int(value) for key, value in request.form.items()
        if key.startswith("roles-") and key.endswith("-role") and value.isdigit()
    ]
    role_names = {
        1: "Student",
        2: "Instructor",
        3: "Scheduler",
        4: "Admin"
    }
    oldest_user_role = (
        UserRole.query
        .filter_by(user_id=user_id)
        .order_by(UserRole.created_at.asc())
        .first()
    )
    
    if request.method == 'GET':
        form.firstname.data = user.firstname
        form.lastname.data = user.lastname
        form.email.data = user.email

        # user's current roles as list of role ids
        user_roles = UserRole.query.filter_by(user_id=user_id).all()
        selected_roles = [ur.role_id for ur in user_roles]

        if 1 in selected_roles:
            form.student_number.data = user.student_number
            form.student_program.data = user.student_program
            form.student_year.data = str(user.student_year)
    else:
        selected_roles = [
            int(value) for key, value in request.form.items()
            if key.startswith("roles-") and key.endswith("-role") and value.isdigit()
        ]

        if form.validate_on_submit():
            try:
                kwargs = {
                    'firstname': form.firstname.data,
                    'lastname': form.lastname.data,
                    'email': form.email.data,
                    'selected_roles': selected_roles
                }

                if 1 in selected_roles:
                    kwargs.update({
                        'student_number': user.student_number if user.student_number else form.student_number.data,
                        'student_program': form.student_program.data,
                        'student_year': form.student_year.data
                    })

                updated_user = edit_user_profile(user.id, **kwargs)

                flash(f"User {updated_user.firstname} {updated_user.lastname}'s profile updated successfully.", "success")
                log_action(
                    current_user.id,
                    datetime.now(),
                    ActionType.UPDATE_ACCOUNT,
                    f"Admin updated user \"ID{updated_user.id} {updated_user.firstname} {updated_user.lastname}\" 's account information."
                )
                return redirect(url_for('admin.admin_user_accounts'))
            except UserCreationError as e:
                flash(str(e), "danger")
    
    return render_template('admin/edit_user.html', user=user, form=form, selected_roles=selected_roles, original_role=oldest_user_role.role_id, role_names=role_names)

@admin_bp.route('/deactivate/<int:user_id>', methods=['POST'])
def deactivate_user(user_id):
    users, firstname, lastname = deactivate_user_account(user_id)
    flash(f"User '{firstname} {lastname}' deactivated successfully.", "success")
    log_action(
        current_user.id,
        datetime.now(),
        ActionType.DEACTIVATE,
        f"Admin deactivated user \"ID{user_id}: {firstname} {lastname}\"."
    )
    return redirect(url_for('admin.admin_user_accounts'))


@admin_bp.route('/activate/<int:user_id>', methods=['POST'])
def activate_user(user_id):
    users, firstname, lastname = activate_user_account(user_id)
    flash(f"User '{firstname} {lastname}' activated successfully.", "success")
    log_action(
        current_user.id,
        datetime.now(),
        ActionType.ACTIVATE,
        f"Admin activated user \"ID{user_id}: {firstname} {lastname}\"."
    )
    return redirect(url_for('admin.admin_user_accounts'))

@admin_bp.route('/user-account/<int:user_id>', methods=['GET'])
def user_profile(user_id):
    user = User.query.get_or_404(user_id)
    role_ids = UserRole.query.filter_by(user_id=user_id).all()
    role = Role.query.filter(Role.id.in_([role.role_id for role in role_ids])).all()
    role_names = [role.name for role in role]
    user.role = ', '.join(role_names)
    return render_template(
        'profile.html',
        current_year=datetime.now().year,
        user=user,
    )


# ==========Courses==========

@admin_bp.route('/courses/', methods=['GET', 'POST'])
def admin_courses():
    name = request.args.get("query")
    courses = get_courses(name=name)
    return render_template(
        'admin/courses.html',
        current_year=datetime.now().year,
        courses=courses
    )

@admin_bp.route('/remove-courses/<int:course_id>', methods=['POST'])
def remove_courses(course_id):
    courses, course_code, title = remove_courses_info(course_id)
    flash(f"Course '{course_code} {title}' removed successfully.", "success")
    return render_template(
        'admin/courses.html',
        current_year=datetime.now().year,
        courses=courses
    )

# ==============Applications==============

@admin_bp.route('/applications', methods=['GET', 'POST'])
def admin_applications():
    name = request.args.get("query")
    applications = get_applications(name=name)
    return render_template(
        'admin/applications.html',
        current_year=datetime.now().year,
        applications = applications
    )

@admin_bp.route('/remove-apps/<int:app_id>', methods=['POST'])
def remove_applications(app_id):
    try:
        applications = remove_applications_info(app_id)
        flash(f"Application ID: {app_id} removed successfully.", "success")
    except Exception as e:
        flash(f"Error removing application: {str(e)}", "error")
        applications = get_applications()  # Get fresh list as fallback
    
    return render_template(
        'admin/applications.html',
        current_year=datetime.now().year,
        applications=applications
    )


# ==============Requests==============

@admin_bp.route('/requests', methods=['GET', 'POST'])
def admin_requests():
    name = request.args.get("query")
    ta_requests = get_requests(name=name)
    return render_template(
        'admin/requests.html',
        current_year=datetime.now().year,
        ta_requests = ta_requests
    )

@admin_bp.route('/remove-requests/<int:request_id>', methods=['POST'])
def remove_requests(request_id):
    ta_requests = remove_requests_info(request_id)
    flash(f"Request ID: {request_id} removed successfully.", "success")
    return render_template(
        'admin/requests.html',
        current_year=datetime.now().year,
        ta_requests = ta_requests
    )

# ==============Assignments==============

@admin_bp.route('/assignments', methods=['GET', 'POST'])
def admin_assignments():
    name = request.args.get("query")
    assignments = get_assignments(name=name)
    return render_template(
        'admin/assignments.html',
        current_year=datetime.now().year,
        assignments = assignments
    )

@admin_bp.route('/remove-assignments/<int:assignment_id>', methods=['POST'])
def remove_assignments(assignment_id):
    assignments = remove_assignments_info(assignment_id)
    flash(f"Assignment ID: {assignment_id} removed successfully.", "success")
    return render_template(
        'admin/assignments.html',
        current_year=datetime.now().year,
        assignments = assignments
    )

# ==============Reviews==============

@admin_bp.route('/reviews', methods=['GET', 'POST'])
def admin_reviews():
    name = request.args.get("query")
    reviews = get_reviews(name=name)
    return render_template(
        'admin/reviews.html',
        current_year=datetime.now().year,
        reviews = reviews
    )

@admin_bp.route('/remove-reviews/<int:review_id>', methods=['POST'])
def remove_reviews(review_id):
    reviews = remove_reviews_info(review_id)
    flash(f"Review ID: {review_id} removed successfully.", "success")
    return render_template(
        'admin/reviews.html',
        current_year=datetime.now().year,
        reviews = reviews
    )

@admin_bp.route('/reports', methods=["GET"])
def admin_reports():
    course_allocations = get_course_allocations()
    student_assignments = get_student_assignments()
    hours_summary = get_hours_summary()

    unfilled_courses = get_unfilled_courses_count()
    overbooked_students = get_overbooked_students_count()

    return render_template(
        'admin/reports.html',
        course_allocations=course_allocations,
        student_assignments=student_assignments,
        hours_summary=hours_summary,
        unfilled_courses=unfilled_courses,
        overbooked_students=overbooked_students,
        current_year=datetime.now().year
    )


@admin_bp.route('/reports/download/<report_type>', methods=["GET"])
def download_report(report_type):
    from io import StringIO
    import csv

    output = StringIO()
    writer = csv.writer(output)

    if report_type == "courses":
        data = get_course_allocations()
        writer.writerow(["Course Code", "Course Title", "TA Name"])
        for row in data:
            writer.writerow([row.course_code, row.course_title, f"{row.ta_firstname} {row.ta_lastname}"])

    elif report_type == "students":
        data = get_student_assignments()
        writer.writerow(["Student Name", "Student Email", "Assigned Course"])
        for row in data:
            writer.writerow([f"{row.firstname} {row.lastname}", row.email, row.course_code])

    elif report_type == "hours":
        data = get_hours_summary()
        writer.writerow(["Course Code", "Requested (TA count)", "Assigned (TA count)"])
        for row in data:
            writer.writerow([row.course_code, row.requested_count, row.assigned_count])



    output.seek(0)
    from flask import Response
    return Response(output, mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment;filename={report_type}_report.csv"})

    
# @admin_bp.route('/reports/download-pdf/<report_type>', methods=['GET'])
# def download_report_pdf(report_type):
#     buffer = BytesIO()
#     p = canvas.Canvas(buffer, pagesize=letter)
#     width, height = letter

#     if report_type == "courses":
#         data = get_course_allocations()
#         p.drawString(100, height - 50, "Course Allocations Report")
#         y = height - 80
#         for row in data:
#             p.drawString(100, y, f"{row.course_code} - {row.course_title} - {row.ta_firstname} {row.ta_lastname}")
#             y -= 20

#     elif report_type == "students":
#         data = get_student_assignments()
#         p.drawString(100, height - 50, "Student Assignments Report")
#         y = height - 80
#         for row in data:
#             p.drawString(100, y, f"{row.firstname} {row.lastname} ({row.email}) - {row.course_code}")
#             y -= 20

#     elif report_type == "hours":
#         data = get_hours_summary()
#         p.drawString(100, height - 50, "Hours Summary Report")
#         y = height - 80
#         for row in data:
#             p.drawString(100, y, f"{row.course_code} - Assigned: {row.assigned_hours}")
#             y -= 20

#     p.save()
#     buffer.seek(0)
#     return Response(buffer, mimetype='application/pdf',
#                     headers={"Content-Disposition": f"attachment;filename={report_type}_report.pdf"})