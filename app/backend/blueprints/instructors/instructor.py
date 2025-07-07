from flask import Blueprint, render_template, request, redirect, url_for, abort, session
from flask_security import auth_required, current_user

instructors_bp = Blueprint('instructors', __name__, url_prefix='/instructors')

@instructors_bp.before_request
def before_instructors_request():
    auth_required('session', 'token')

    if not current_user.has_role('instructor'):
        abort(403)
    else:
        session['current_role'] = 'instructor'

@instructors_bp.route('/')
def index():
    return render_template('instructor_dashboard.html')

@instructors_bp.route('/requests', methods=['GET', 'POST'])
def instructor_requests():
    return render_template('instructor_requests.html')

@instructors_bp.route('/student/<string:name>')
def get_student_by_name(name):
    return render_template('instructor_dashboard.html', name=name)

@instructors_bp.route('/course/<string:course_name>')
def get_course_by_name(course_name):
    return render_template('instructor_dashboard.html', course_name=course_name)

@instructors_bp.route('/student/<string:name>/id/<int:id>')
def get_student_by_name_and_id(name, id):
    return render_template('instructor_dashboard.html', name=name, id=id)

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
    return render_template('ta_profile.html', ta=ta)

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

    return render_template('ta_reviews.html', ta_id=ta_id, ta_name=ta['name']) 