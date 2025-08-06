from app.extensions import db
from flask import flash, abort
import secrets
from app.models import (User, UserRole, Role, Course, TAApplication, TARequest, TAAssignment, TAReview, Date, ActionType, AuditLog)
from flask_security.utils import hash_password
from sqlalchemy.orm import aliased
from sqlalchemy import or_, and_, func
from datetime import datetime
from zoneinfo import ZoneInfo

PACIFIC = ZoneInfo("America/Vancouver")

# service that returns a list of the users in the database.
# TODO when the database connects each user to their role, this query must be updated. It must join the users table and the user_roles table and 
# get the user role as a part of the query

# ==========Audit Log==========
ACTION_LABEL_TO_ENUM = {
    "Account Creation": ActionType.NEW_USER,
    "Login": ActionType.LOGIN,
    "Account Activation": ActionType.ACTIVATE,
    "Account Deactivation": ActionType.DEACTIVATE,
    "Account Update": ActionType.UPDATE_ACCOUNT,
    "Application Submission": ActionType.APPLICATION,
    "Application Withdraw": ActionType.WITHDRAW,
    "Profile Creation": ActionType.PROFILE_UPDATE,
    "TA Request Creation": ActionType.REQUEST,
    "TA Request Update": ActionType.UPDATE_REQUEST,
    "TA Allocation": ActionType.ASSIGNMENT,
    "TA Acceptance": ActionType.ACCEPT_OFFER,
    "TA Decline": ActionType.DECLINE
}

def search_logs(query, date_from=None, date_to=None, action_label=None):
    filters = []
    if query:
        users = get_users(name=query)
        if users:
            filters.append(AuditLog.user_id == users[0]['id'])
        else:
            return AuditLog.query.filter(False).order_by(AuditLog.timestamp.desc())

    if date_from:
        filters.append(AuditLog.timestamp >= date_from)
    if date_to:
        filters.append(AuditLog.timestamp <= date_to)

    if action_label and action_label != "All Actions":
        action_type = ACTION_LABEL_TO_ENUM.get(action_label)
        if action_type:
            filters.append(AuditLog.action_type == action_type)

    return AuditLog.query.filter(*filters).order_by(AuditLog.timestamp.desc())
# ==========Dates==========

def set_term_date(data):
    year = data.get("year")  # e.g. "2025/26"
    session = data.get("session")
    term = data.get("term")
    date_type = data.get('date_type')

    if not year:
        return False, "Year is required."
    elif not session:
        return False, "Session is required."
    elif not term:
        return False, "Term is required."

    # Parse the year string "2025/26"
    parts = year.split('/')
    left_year = int(parts[0])
    right_year_full = left_year + 1

    if session == "Winter" and term == "T1":
        selected_year = left_year
    elif session == "Winter" and term == "T2":
        selected_year = right_year_full
    elif session == "Summer":
        selected_year = left_year
    else:
        raise ValueError("Invalid session or term selection.")

    print("Selected Year:", selected_year)

    term_name = f"{session} {term} {selected_year}"
    
    check_term = db.session.query(Date).filter_by(
        year=selected_year,
        session=session,
        term=term
    ).first()
    if check_term:
        try:
            if date_type == "term":
                if data.get("term-start-date"):
                    check_term.academic_start = datetime.strptime(data["term-start-date"], "%Y-%m-%d")
                if data.get("term-end-date"):
                    check_term.academic_end = datetime.strptime(data["term-end-date"], "%Y-%m-%d")
            elif date_type == "application":
                if data.get("student-app-start-date"):
                    check_term.application_start = datetime.strptime(data["student-app-start-date"], "%Y-%m-%d")
                if data.get("student-app-end-date"):
                    check_term.application_end = datetime.strptime(data["student-app-end-date"], "%Y-%m-%d")
            elif date_type == "ta_request":
                if data.get("req-start-date"):
                    check_term.ta_request_start = datetime.strptime(data["req-start-date"], "%Y-%m-%d")
                if data.get("req-end-date"):
                    check_term.ta_request_end = datetime.strptime(data["req-end-date"], "%Y-%m-%d")

            db.session.commit()
            return True, f"Term {term_name} updated successfully!"

        except Exception as e:
            db.session.rollback()
            return False, str(e)
    else:
        try:
            new_term_kwargs = dict(
                name=term_name,
                year=selected_year,
                session=session,
                term=term,
                is_active=False
            )
            if date_type == "term":
                new_term_kwargs["academic_start"] = datetime.strptime(data.get("term-start-date"), "%Y-%m-%d") if data.get("term-start-date") else None
                new_term_kwargs["academic_end"] = datetime.strptime(data.get("term-end-date"), "%Y-%m-%d") if data.get("term-end-date") else None
            elif date_type == "application":
                new_term_kwargs["application_start"] = datetime.strptime(data.get("student-app-start-date"), "%Y-%m-%d") if data.get("student-app-start-date") else None
                new_term_kwargs["application_end"] = datetime.strptime(data.get("student-app-end-date"), "%Y-%m-%d") if data.get("student-app-end-date") else None
            else:
                new_term_kwargs["ta_request_start"] = datetime.strptime(data.get("req-start-date"), "%Y-%m-%d") if data.get("req-start-date") else None
                new_term_kwargs["ta_request_end"] = datetime.strptime(data.get("req-end-date"), "%Y-%m-%d") if data.get("req-end-date") else None

            new_term = Date(**new_term_kwargs)
            db.session.add(new_term)
            db.session.commit()
            return True, f"Term {term_name} saved successfully!"
        except Exception as e:
            db.session.rollback()
            return False, str(e)
        
def get_dates():
    dates = db.session.query(Date).all()
    return dates

def manage_term_dates(term_id):
    term_to_manage = db.session.query(Date).filter_by(id=term_id).first()
    if term_to_manage is None:
            abort(404)
    try:
        if term_to_manage.is_active:
            term_to_manage.is_active = False
        else:
            term_to_manage.is_active = True
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(e)
    return term_to_manage

# ==========User==========

def get_users(role=None, name=None, status=None):
    try:
        query = (
            db.session.query(
                User.id,
                User.firstname,
                User.lastname,
                User.email,
                User.active,
                Role.name
            )
            .outerjoin(UserRole, User.id == UserRole.user_id)
            .outerjoin(Role, UserRole.role_id == Role.id)
        )

        if role:
            query = query.filter(Role.name == role)

        if name:
            name_parts = name.strip().split()

            if len(name_parts) == 1:  # only one word
                part_like = f"%{name_parts[0]}%"
                query = query.filter(
                    or_(
                        User.firstname.ilike(part_like),
                        User.lastname.ilike(part_like),
                        User.email.ilike(part_like)
                    )
                )
            elif len(name_parts) >= 2:  # two or more parts
                first_like = f"%{name_parts[0]}%"
                last_like = f"%{name_parts[1]}%"
                query = query.filter(
                    and_(
                        User.firstname.ilike(first_like),  # first name match first part
                        User.lastname.ilike(last_like)  # last name match second part
                    )
                )

        if status is not None:
            if status == "active":
                query = query.filter(User.active == True)
            elif status == "inactive":
                query = query.filter(User.active == False)

        users_data = query.all()

        user_list = [
            {
                'id': user.id,
                'firstname': user.firstname,
                'lastname': user.lastname,
                'email': user.email,
                'role': user.name,
                'active': 1 if user.active else 0
            }
            for user in users_data
        ]

    except Exception as e:
        print(f"Error querying database: {e}")
        user_list = []

    return user_list


def deactivate_user_account(user_id):

    user_to_deactivate = db.session.query(User).filter_by(id=user_id).first()
    if user_to_deactivate is None:
            abort(404)
    try:
        user_to_deactivate.active = False
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(e)

    users = get_users()
    return users, user_to_deactivate.firstname, user_to_deactivate.lastname


def activate_user_account(user_id):

    user_to_activate = db.session.query(User).filter_by(id=user_id).first()
    if user_to_activate is None:
            abort(404)
    try:
        user_to_activate.active = True
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(e)
        
    users = get_users()
    return users, user_to_activate.firstname, user_to_activate.lastname


class UserCreationError(Exception):
     pass


def create_new_user(firstname, lastname, email, password, selected_roles, student_number=None, student_program=None, student_year=None):
     
    if User.query.filter_by(email=email).first():
         raise UserCreationError(f"A user with the email '{email}' already exists")
    
    try:
        new_user = User(
            firstname=firstname,
            lastname=lastname,
            email=email,
            password = hash_password(password),
            fs_uniquifier = secrets.token_hex(32)
        )

        if 1 in selected_roles:
            new_user.student_number = student_number
            new_user.student_program = student_program
            new_user.student_year = student_year

        db.session.add(new_user)
        db.session.flush()
        roles = []

        for role_id in selected_roles:
            new_user_role = UserRole(user_id=new_user.id, role_id=role_id, created_at=datetime.now(PACIFIC))
            db.session.add(new_user_role)
            role = Role.query.filter_by(id=role_id).first()
            if role:
                roles.append(role.name)

        roles_str = ", ".join(roles)

        db.session.commit()

        return new_user, roles_str
    
    except Exception as e:
        db.session.rollback()
        flash(f"Error creating user: {e}", "error")
        raise UserCreationError(f"Could not create user due to error: {e}")


def edit_user_profile(user_id, firstname, lastname, email, selected_roles, student_number=None, student_program=None, student_year=None):
    print("Entered edit_user_profile")

    user_to_edit = db.session.get(User, user_id)
    if user_to_edit is None:
        abort(404)

    try:
        user_to_edit.firstname = firstname
        user_to_edit.lastname = lastname
        user_to_edit.email = email

        UserRole.query.filter_by(user_id=user_id).delete()

        for role_id in selected_roles:
            new_user_role = UserRole(user_id=user_id, role_id=role_id, created_at=datetime.now(PACIFIC))
            db.session.add(new_user_role)

        if 1 in selected_roles:
            user_to_edit.student_number = student_number
            user_to_edit.student_program = student_program
            user_to_edit.student_year = student_year
        else:
            user_to_edit.student_program = None
            user_to_edit.student_year = None
        
        db.session.add(user_to_edit)
        db.session.commit()
    
    except Exception as e:
        db.session.rollback()
        flash(f"Error updating user: {e}", "error")

    return user_to_edit

# ==========Courses==========

def get_courses(name=None):

    try:

        query = (
            db.session.query(
                Course.id,
                Course.course_code,
                Course.title,
                Course.section,
                Course.is_active,
                Course.instructor_id,
                User.firstname,
                User.lastname
            )
            .join(User, Course.instructor_id == User.id)
        )

        if name:
            name_like = f"%{name}%"
            query = query.filter(
                or_(
                    Course.course_code.ilike(name_like),
                    Course.title.ilike(name_like),
                )
            )

        course_data = query.all()

        course_list = []
        for course in course_data:
            course_info = {
                'id': course.id,
                'course_code': course.course_code,
                'title': course.title,
                'section': course.section,
                'instructor_id': course.instructor_id,
                'instructor_name': f"{course.firstname} {course.lastname}",
                'is_active': 1 if course.is_active else 0
            }
            course_list.append(course_info)
    except Exception as e:
        print(f"Error querying database: {e}")
        course_list = []

    return course_list

def remove_courses_info(course_id):

    course_to_remove = db.session.query(Course).filter_by(id=course_id).first()
    request_to_deactivate = db.session.query(TARequest).filter_by(course_id=course_id).first()
    application_to_deactivate = db.session.query(TAApplication).filter_by(course_id=course_id).first()
    assignment_to_deactivate = db.session.query(TAAssignment).filter_by(course_id=course_id).first()

    if course_to_remove is None:
            abort(404)
    try:
        course_to_remove.is_active = False
        if request_to_deactivate is not None:
            request_to_deactivate.is_active = False
        if application_to_deactivate is not None:
            application_to_deactivate.is_active = False 
        if assignment_to_deactivate is not None:
            assignment_to_deactivate.is_active = False
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(f"Error removing course: {e}", flush=True)

    courses = get_courses()
    return courses, course_to_remove.course_code, course_to_remove.title



# ==========Applications==========

def get_applications(name=None):
    try:
        Student = aliased(User)
        Instructor = aliased(User)

        query = (
            db.session.query(
                TAApplication.id,
                TAApplication.student_id,
                TAApplication.course_id,
                TAApplication.is_active,
                Student.firstname.label('student_firstname'),
                Student.lastname.label('student_lastname'),
                Student.id.label('student_id'),
                Course.course_code,
                Course.title,
                Course.section,
                Instructor.firstname.label('instructor_firstname'),
                Instructor.lastname.label('instructor_lastname')
            )
            .join(Student, TAApplication.student_id == Student.id)
            .join(Course, TAApplication.course_id == Course.id)
            .join(Instructor, Course.instructor_id == Instructor.id)
        )

        if name:
            name_like = f"%{name}%"
            query = query.filter(
                or_(
                    Student.firstname.ilike(name_like),
                    Student.lastname.ilike(name_like),
                    Course.course_code.ilike(name_like),
                    Course.title.ilike(name_like)
                )
            )

        application_data = query.all()

        application_list = []
        for app in application_data:
            application_info = {
                'id': app.id,
                'student_id': app.student_id,
                'student_name': f"{app.student_firstname} {app.student_lastname}",
                'course_id': app.course_id,
                'course_code': app.course_code,
                'title': app.title,
                'section': app.section,
                'instructor_name': f"{app.instructor_firstname} {app.instructor_lastname}",
                'is_active': 1 if app.is_active else 0
            }
            application_list.append(application_info)

    except Exception as e:
        print(f"Error querying database: {e}")
        application_list = []

    return application_list

def remove_applications_info(application_id):

    application_to_remove = db.session.query(TAApplication).filter_by(id=application_id).first()
    student_id = application_to_remove.student_id if application_to_remove else None
    course_id = application_to_remove.course_id if application_to_remove else None
    assignments_to_remove = db.session.query(TAAssignment).filter_by(student_id=student_id, course_id=course_id).all()

    if application_to_remove is None:
            abort(404)
    try:
        application_to_remove.is_active = False
        for assignment_to_remove in assignments_to_remove:
            if assignment_to_remove.is_active:
                assignment_to_remove.is_active = False
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(f"Error removing course: {e}", flush=True)

    applications = get_applications()
    return applications


# ==========Requests==========

def get_requests(name=None):

    try:
        query = (
            db.session.query(
                TARequest.id,
                TARequest.instructor_id,
                TARequest.course_id,
                TARequest.is_active,
                User.firstname,
                User.lastname,
                Course.course_code,
                Course.title,
                Course.section
            )
            .join(User, TARequest.instructor_id == User.id)
            .join(Course, TARequest.course_id == Course.id)
        )

        if name:
            name_like = f"%{name}%"
            query = query.filter(
                or_(
                    User.firstname.ilike(name_like),
                    User.lastname.ilike(name_like),
                    Course.course_code.ilike(name_like),
                    Course.title.ilike(name_like),
                )
            )

        request_data = query.all()

        request_list = []
        for request in request_data:
            request_info = {
                'id': request.id,
                'course_id': request.course_id,
                'course_code': request.course_code,
                'title': request.title,
                'section': request.section,
                'instructor_id': request.instructor_id,
                'instructor_name': f"{request.firstname} {request.lastname}",
                'is_active': 1 if request.is_active else 0
            }
            request_list.append(request_info)

    except Exception as e:
        print(f"Error querying database: {e}")
        request_list = []

    return request_list

def remove_requests_info(request_id):

    requests_to_remove = db.session.query(TARequest).filter_by(id=request_id).first()
    if requests_to_remove is None:
            abort(404)
    try:
        requests_to_remove.is_active = False
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(f"Error removing course: {e}", flush=True)

    requests = get_requests()
    return requests

# ==========Assignments==========

def get_assignments(name=None):

    try:
        query = (
            db.session.query(
                TAAssignment.id,
                TAAssignment.student_id,
                TAAssignment.course_id,
                TAAssignment.is_active,
                User.firstname,
                User.lastname,
                Course.course_code,
                Course.title,
                Course.section
            )
            .join(User, TAAssignment.student_id == User.id)
            .join(Course, TAAssignment.course_id == Course.id)
        )

        if name:
            name_like = f"%{name}%"
            query = query.filter(
                or_(
                    User.firstname.ilike(name_like),
                    User.lastname.ilike(name_like),
                    Course.course_code.ilike(name_like),
                    Course.title.ilike(name_like),
                )
            )

        assignment_data = query.all()

        assignment_list = []
        for assignment in assignment_data:
            assignment_info = {
                'id': assignment.id,
                'course_id': assignment.course_id,
                'course_code': assignment.course_code,
                'title': assignment.title,
                'section': assignment.section,
                'student_id': assignment.student_id,
                'student_name': f"{assignment.firstname} {assignment.lastname}",
                'is_active': 1 if assignment.is_active else 0
            }
            assignment_list.append(assignment_info)
    except Exception as e:
        print(f"Error querying database: {e}")
        assignment_list = []

    return assignment_list

def remove_assignments_info(assignment_id):

    assignment_to_remove = db.session.query(TAAssignment).filter_by(id=assignment_id).first()
    if assignment_to_remove is None:
            abort(404)
    try:
        assignment_to_remove.is_active = False
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(f"Error removing course: {e}", flush=True)

    assignments = get_assignments()
    return assignments

# ==========Reviews==========

def get_reviews(name=None):
    try:
        Student = aliased(User)
        Instructor = aliased(User)

        query = (
            db.session.query(
                TAReview.id,
                TAReview.student_id,
                TAReview.reviewer_id,
                TAReview.course_id,
                TAReview.is_active,
                Course.course_code,
                Course.title,
                Course.section,
                Student.firstname.label('student_firstname'),
                Student.lastname.label('student_lastname'),
                Instructor.firstname.label('instructor_firstname'),
                Instructor.lastname.label('instructor_lastname')
            )
            .join(Student, TAReview.student_id == Student.id)
            .join(Course, TAReview.course_id == Course.id)
            .join(Instructor, TAReview.reviewer_id == Instructor.id)
        )

        if name:
            name_like = f"%{name}%"
            query = query.filter(
                or_(
                    Student.firstname.ilike(name_like),
                    Student.lastname.ilike(name_like),
                    Instructor.firstname.ilike(name_like),
                    Instructor.lastname.ilike(name_like),
                    Course.course_code.ilike(name_like),
                    Course.title.ilike(name_like)
                )
            )

        review_data = query.all()

        review_list = []
        for review in review_data:
            review_info = {
                'id': review.id,
                'student_id': review.student_id,
                'reviewer_id': review.reviewer_id,
                'student_name': f"{review.student_firstname} {review.student_lastname}",
                'course_id': review.course_id,
                'course_code': review.course_code,
                'title': review.title,
                'section': review.section,
                'instructor_name': f"{review.instructor_firstname} {review.instructor_lastname}",
                'is_active': 1 if review.is_active else 0
            }
            review_list.append(review_info)
    except Exception as e:
        print(f"Error querying database: {e}")
        review_list = []

    return review_list

def remove_reviews_info(review_id):

    review_to_remove = db.session.query(TAReview).filter_by(id=review_id).first()
    if review_to_remove is None:
            abort(404)
    try:
        review_to_remove.is_active = False
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(f"Error removing course: {e}", flush=True)

    reviews = get_reviews()

    return reviews
def get_course_allocations():
    return (
        db.session.query(Course.course_code, Course.title.label('course_title'),
                         User.firstname.label('ta_firstname'), User.lastname.label('ta_lastname'))
        .join(TAAssignment, TAAssignment.course_id == Course.id)
        .join(User, User.id == TAAssignment.student_id)
        .filter(TAAssignment.is_active == True)
        .all()
    )

def get_student_assignments():
    return (
        db.session.query(User.firstname, User.lastname, User.email, Course.course_code)
        .join(TAAssignment, TAAssignment.student_id == User.id)
        .join(Course, Course.id == TAAssignment.course_id)
        .filter(TAAssignment.is_active == True)
        .all()
    )


def get_hours_summary():
    return (
        db.session.query(
            Course.course_code,
            func.count(TARequest.id).label('requested_count'),
            func.count(TAAssignment.id).label('assigned_count')
        )
        .outerjoin(TARequest, TARequest.course_id == Course.id)
        .outerjoin(TAAssignment, TAAssignment.course_id == Course.id)
        .group_by(Course.course_code)
        .all()
    )



def get_unfilled_courses_count():
    """Return the number of courses without any TA assignments."""
    subquery = db.session.query(TAAssignment.course_id).distinct()
    count = db.session.query(Course).filter(~Course.id.in_(subquery)).count()
    return count


def get_overbooked_students_count():
    """
    Return the number of students assigned to more than 1 course (or > some threshold).
    For now, threshold = 1 (students with multiple courses).
    """
    return (
        db.session.query(User.id)
        .join(TAAssignment, User.id == TAAssignment.student_id)
        .group_by(User.id)
        .having(func.count(TAAssignment.course_id) > 1)
        .count()
    )

