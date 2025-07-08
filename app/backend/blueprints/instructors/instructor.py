from flask import Blueprint, render_template, request, redirect, url_for, abort
from flask_security import auth_required, current_user
from app.extensions import db
from flask import Blueprint, render_template, request, redirect, url_for
from app.models import (
    User, Course, TARequest, LabSchedule, TAAssignment,
    TARequestStatus, InstructorRequestResponse
)

instructors_bp = Blueprint('instructors', __name__, url_prefix='/instructors')

@instructors_bp.before_request
def before_instructors_request():
    auth_required('session', 'token')

    if not current_user.has_role('instructor'):
        abort(403)

@instructors_bp.route('/', endpoint='index')
def index():
    return redirect(url_for('instructors.instructor_dashboard'))

@instructors_bp.route(
    '/requests/<int:course_id>',
    methods=['GET', 'POST']
)
def instructor_requests(course_id):
    instructor_id = current_user.id
    ta_request = TARequest.query.filter_by(
        course_id=course_id,
        instructor_id=instructor_id
    ).first()

    if request.method == 'POST':
        # Parse form data
        course_id_str = request.form.get('course_id')
        try:
            course_id = int(course_id_str)
        except (TypeError, ValueError):
            course_id = 0
        if course_id == 0:
            course_id = request.form.get('selected_course_id')
        num_tas = request.form.get('numTAs')
        min_gpa = request.form.get('minGPA')
        min_grade = request.form.get('minGrade')
        how_recent = request.form.get('howRecent')
        academic_level = request.form.get('academicLevel')
        must_have_taken = bool(request.form.get('mustHaveTaken'))
        has_tad_before = bool(request.form.get('hasTAdBefore'))
        min_rating = request.form.get('minRating')
        roles = request.form.getlist('roles')

        response_data = {
            "num_tas": num_tas,
            "min_gpa": min_gpa,
            "min_grade": min_grade,
            "how_recent": how_recent,
            "academic_level": academic_level,
            "must_have_taken": must_have_taken,
            "has_tad_before": has_tad_before,
            "min_rating": min_rating,
            "preferred_roles": roles
        }

        if ta_request:
            ta_request.status = TARequestStatus.Pending
            existing = InstructorRequestResponse.query.filter_by(request_id=ta_request.id).first()
            if existing:
                existing.r_responses_details = response_data
            else:
                new_resp = InstructorRequestResponse(
                    request_id=ta_request.id,
                    r_question_id=1,
                    r_responses_details=response_data
                )
                db.session.add(new_resp)
        else:
            ta_request = TARequest(
                course_id=course_id,
                instructor_id=instructor_id,
                status=TARequestStatus.Pending
            )
            db.session.add(ta_request)
            db.session.flush()
            new_resp = InstructorRequestResponse(
                request_id=ta_request.id,
                r_question_id=1,
                r_responses_details=response_data
            )
            db.session.add(new_resp)

        db.session.commit()
        return redirect(url_for('instructors.instructor_dashboard'))

    # GET: prefill form if existing
    existing_response_data = {}
    if ta_request:
        latest_resp = (
            InstructorRequestResponse
            .query
            .filter_by(request_id=ta_request.id)
            .order_by(InstructorRequestResponse.id.desc())
            .first()
        )
        if latest_resp and latest_resp.r_responses_details:
            existing_response_data = latest_resp.r_responses_details

    # Collate all historical requests for display
    all_reqs = TARequest.query.filter_by(
        course_id=course_id,
        instructor_id=instructor_id
    ).all()
    for req in all_reqs:
        req.request_responses = (
            InstructorRequestResponse.query
            .filter_by(request_id=req.id)
            .order_by(InstructorRequestResponse.id.desc())
            .all()
        )

    courses_without_requests = (
        Course.query
        .filter_by(instructor_id=instructor_id)
        .outerjoin(TARequest, TARequest.course_id == Course.id)
        .filter(TARequest.id == None)  # No TARequest linked to course
        .all()
    )

    return render_template(
        'instructor/instructor_requests.html',
        course_id=course_id,
        courses=courses_without_requests,
        existing=existing_response_data,
        requests=all_reqs
    )

@instructors_bp.route('/dashboard')
def instructor_dashboard():
    instructor_id = request.args.get('instructor_id', type=int, default=2)
    courses = Course.query.filter_by(instructor_id=instructor_id).all()

    course_info = []
    for course in courses:
        assignments = TAAssignment.query.filter_by(course_id=course.id).all()
        lab_count = LabSchedule.query.filter_by(course_id=course.id).count()
        assigned_tas = len(assignments)

        # Determine request status
        all_requests = TARequest.query.filter_by(
            course_id=course.id,
            instructor_id=instructor_id
        ).all()
        if not all_requests:
            status = "Not Requested"
        elif all(r.status == TARequestStatus.Filled for r in all_requests):
            status = "Filled"
        elif any(r.status == TARequestStatus.Pending for r in all_requests):
            status = "Pending"
        else:
            status = "In Progress"

        assigned_students = [
            f"{User.query.get(a.student_id).firstname} {User.query.get(a.student_id).lastname}"
            if User.query.get(a.student_id) else "Unknown"
            for a in assignments
        ]

        # Grab newest request + response
        latest_req = (
            TARequest
            .query
            .filter_by(course_id=course.id, instructor_id=instructor_id)
            .order_by(TARequest.id.desc())
            .first()
        )
        requested_count = 0
        response_data = {}
        if latest_req:
            latest_resp = (
                InstructorRequestResponse
                .query
                .filter_by(request_id=latest_req.id)
                .order_by(InstructorRequestResponse.id.desc())
                .first()
            )
            if latest_resp and latest_resp.r_responses_details:
                response_data = latest_resp.r_responses_details
                try:
                    requested_count = int(response_data.get("num_tas", 0))
                except (TypeError, ValueError):
                    requested_count = 0

        course_info.append({
            "course": course,
            "lab_count": lab_count,
            "assigned_count": assigned_tas,
            "request_status": status,
            "assigned_students": assigned_students,
            "requested_count": requested_count,
            "request_data": response_data
        })

    return render_template('instructor/instructor_dashboard.html', courses=course_info)

# @instructors_bp.route('/requests', methods=['GET', 'POST'])
# def instructor_requests():
#     instructor_id = request.args.get('instructor_id', type=int, default=2)

#     if request.method == 'POST':
#         course_id = request.form.get('course_id')
#         num_tas = request.form.get('numTAs')
#         min_gpa = request.form.get('minGPA')
#         min_grade = request.form.get('minGrade')
#         how_recent = request.form.get('howRecent')
#         academic_level = request.form.get('academicLevel')
#         must_have_taken = bool(request.form.get('mustHaveTaken'))
#         has_tad_before = bool(request.form.get('hasTAdBefore'))
#         min_rating = request.form.get('minRating')
#         roles = request.form.getlist('roles')  # multiple checkbox values

#         ta_request = TARequest(
#             course_id=course_id,
#             instructor_id=instructor_id,
#             status=TARequestStatus.Pending
#         )
#         db.session.add(ta_request)
#         db.session.flush()

#         response_data = {
#             "num_tas": num_tas,
#             "min_gpa": min_gpa,
#             "min_grade": min_grade,
#             "how_recent": how_recent,
#             "academic_level": academic_level,
#             "must_have_taken": must_have_taken,
#             "has_tad_before": has_tad_before,
#             "min_rating": min_rating,
#             "preferred_roles": roles
#         }

#         response = InstructorRequestResponse(
#             request_id=ta_request.id,
#             r_question_id=999,  # temporary dummy
#             r_responses_details=response_data
#         )
#         db.session.add(response)
#         db.session.commit()
#         return redirect(url_for('instructors.instructor_requests'))

#     # For GET: show current requests + course list
#     courses = Course.query.filter_by(instructor_id=instructor_id).all()
#     course_ids = [c.id for c in courses]
#     requests = TARequest.query.filter(TARequest.course_id.in_(course_ids)).all()

#     return render_template('instructor_requests.html', courses=courses, requests=requests)


@instructors_bp.route('/student/<string:name>')
def get_student_by_name(name):
    return render_template('instructor/instructor_dashboard.html', name=name)

@instructors_bp.route('/course/<string:course_name>')
def get_course_by_name(course_name):
    return render_template('instructor/instructor_dashboard.html', course_name=course_name)

@instructors_bp.route('/student/<string:name>/id/<int:id>')
def get_student_by_name_and_id(name, id):
    return render_template('instructor/instructor_dashboard.html', name=name, id=id)

@instructors_bp.route('/profile/<int:ta_id>')
def ta_profile(ta_id):
    # Placeholder for fetching TA data
    tas = {
        1: {"id": 1, "name": "Alice Smith", "email": "alice.smith@example.com", "program": "Computer Science", "year": "4th", "rating": 4.5, "comments": "Alice is a great TA."},
        2: {"id": 2, "name": "Bob Lee", "email": "bob.lee@example.com", "program": "Data Science", "year": "3rd", "rating": 4.2, "comments": "Bob is very helpful."},
        3: {"id": 3, "name": "Charlie Brown", "email": "charlie.brown@example.com", "program": "Computer Science", "year": "2nd", "rating": 4.8, "comments": "Excellent TA."},
    }
    ta = tas.get(ta_id)
    if not ta:
        return "TA not found", 404
    return render_template('instructor/ta_profile.html', ta=ta)

@instructors_bp.route('/reviews/<int:ta_id>', methods=['GET', 'POST'])
def ta_reviews(ta_id):
    tas = {
        1: {"name": "Alice Smith"},
        2: {"name": "Bob Lee"},
        3: {"name": "Charlie Brown"},
    }
    ta = tas.get(ta_id)

    if not ta:
        return "TA not found", 404

    if request.method == 'POST':
        print(f"Review for {ta['name']}:")
        print(f"Overall Rating: {request.form.get('overall_rating')}")
        print(f"Q1: {request.form.get('q1')}")
        print(f"Q2: {request.form.get('q2')}")
        print(f"Q3: {request.form.get('q3')}")
        print(f"Q4: {request.form.get('q4')}")
        print(f"Q5: {request.form.get('q5')}")
        print(f"Comments: {request.form.get('comments')}")
        return redirect(url_for('instructors.index'))

    return render_template('instructor/ta_reviews.html', ta_id=ta_id, ta_name=ta['name']) 