import pytest
from app import create_app, db
from app.models import User, UserRole, Course, TAAssignment, TARequest, InstructorRequestResponse, TARequestStatus, TAReview
import secrets
from datetime import date


# ============ Dashboard ============
def test_instructor_dashboard(client, sample_users):
    instructor = sample_users['instructor']
    client.post('/login', data={
        'email': instructor.email,
        'password': 'dummyhash2'
    }, follow_redirects=True)

    response = client.get('/instructors/')
    assert response.status_code == 200
    assert b'Instructor Dashboard' in response.data


def test_non_instructor_access_denied(app, client, sample_users):
    student = sample_users['student']
    client.post('/login', data={
        'email': student.email,
        'password': 'dummyhash1'
    }, follow_redirects=True)

    response = client.get(f'/instructors/?instructor_id={student.id}')
    assert response.status_code == 403


# ============ UR3.2 ============
def test_view_assigned_courses(app, client, sample_users, sample_course):
    instructor = sample_users['instructor']
    # Login
    with client:
        client.post('/login', data={
            'email': instructor.email,
            'password': 'dummyhash2'
        }, follow_redirects=True)

        response = client.get(f'/instructors/?instructor_id={instructor.id}')
        print(response.data.decode())
        assert response.status_code == 200
        assert b'COSC499' in response.data
        assert b"Capstone Project" in response.data
        assert b'COSC328' in response.data
        assert b"Computer Network" in response.data


def test_dashboard_no_courses(app, client):
    with app.app_context():
        new_user = User(firstname="Empty", lastname="Prof", email="empty@ubc.ca", password="pass", fs_uniquifier=secrets.token_hex(16))
        db.session.add(new_user)
        db.session.flush()
        new_user_id = new_user.id
        db.session.add(UserRole(user_id=new_user.id, role_id=2))  # Instructor role
        db.session.commit()

    # Login
    client.post('/login', data={
        'email': 'empty@ubc.ca',
        'password': 'pass'
    }, follow_redirects=True)

    resp = client.get(f"/instructors/?instructor_id={new_user_id}")
    assert b"My Courses - TA Request Status" in resp.data  # Still renders table


def test_instructor_request_status(app, client, sample_users, sample_course, sample_ta_request):
    instructor = sample_users['instructor']
    # Login
    client.post('/login', data={
        'email': instructor.email,
        'password': 'dummyhash2'
    }, follow_redirects=True)

    response = client.get(f"/instructors/?instructor_id={instructor.id}")
    print(response.data.decode())
    assert response.status_code == 200
    # Check TA request info
    assert b"Pending" in response.data
    assert b"0/5" in response.data


def test_course_with_no_requests(app, client, sample_users, sample_course):
    instructor = sample_users['instructor']
    # Login
    client.post('/login', data={
        'email': instructor.email,
        'password': 'dummyhash2'
    }, follow_redirects=True)

    response = client.get(f'/instructors/?instructor_id={instructor.id}')
    assert b"Not Requested" in response.data # Confirm that there is a course not requested


def test_instructor_requests_and_assignments(app, client, sample_users, sample_course, sample_ta_request, sample_ta_assignment):
    instructor = sample_users['instructor']
    # Login
    client.post('/login', data={
        'email': instructor.email,
        'password': 'dummyhash2'
    }, follow_redirects=True)

    # Check Dashboard
    dash = client.get(f"/instructors/?instructor_id={instructor.id}")
    print(dash.data.decode())
    assert dash.status_code == 200
    assert b"COSC328" in dash.data
    assert b"Pending" in dash.data
    assert b"Jane Doe" in dash.data
    assert b"1/5" in dash.data # confirm TA is assigned


def test_instructor_request_form_invalid_data(app, client, sample_users, sample_course):
    instructor = sample_users['instructor']
    course = sample_course['course']
    course_id = course.id
    # Login
    client.post('/login', data={
        'email': instructor.email,
        'password': 'dummyhash2'
    }, follow_redirects=True)

    # Missing required field (e.g. numTAs)
    response = client.post(f"/instructors/requests/{course_id}", data={
        "course_id": course_id,
        "minGPA": "3.2",  # missing numTAs
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Request TAs" in response.data  # Still on request page


def test_request_vs_update_links(app, client, sample_users, sample_course):
    instructor = sample_users['instructor']
    course = sample_course['course']
    course_id = course.id
    # Login
    client.post('/login', data={
        'email': instructor.email,
        'password': 'dummyhash2'
    }, follow_redirects=True)

    # No request for COSC 328 yet
    response = client.get(f"/instructors/?instructor_id={instructor.id}")
    assert b"Request TAs" in response.data

    # Now simulate a TA request
    client.post(f"/instructors/requests/{course_id}", data={
        "course_id": course_id,
        "numTAs": "5",
        "minGPA": "3.2",
        "minGrade": "A-",
        "howRecent": "Within 1 year",
        "academicLevel": "Year 4",
        "mustHaveTaken": "on",
        "hasTAdBefore": "on",
        "minRating": "4.2",
        "roles": ["Grading", "Office Hours"]
    }, follow_redirects=True)

    response = client.get(f"/instructors/?instructor_id={instructor.id}")
    assert b"Update Request" in response.data


def test_update_existing_ta_request(app, client, sample_users, sample_course):
    instructor = sample_users['instructor']
    course = sample_course['course']
    course_id = course.id
    # Login
    client.post('/login', data={
        'email': instructor.email,
        'password': 'dummyhash2'
    }, follow_redirects=True)

    # Update Request
    client.post(f"/instructors/requests/{course_id}", data={
        "course_id": course_id,
        "numTAs": "9",
        "minGPA": "3.2",
        "minGrade": "A-",
        "howRecent": "Within 1 year",
        "academicLevel": "Year 4",
        "mustHaveTaken": "on",
        "hasTAdBefore": "on",
        "minRating": "4.2",
        "roles": ["Grading", "Office Hours"]
    }, follow_redirects=True)

    # Confirm dashboard reflects updated count
    response = client.get(f"/instructors/?instructor_id={instructor.id}")
    assert b"0/9" in response.data

def test_review_ta(app, client, sample_users, sample_course, sample_ta_assignment):
    instructor = sample_users['instructor']
    student = sample_users['student']
    course = sample_course['course']
    course_id = course.id
    client.post('/login', data={
        'email': instructor.email,
        'password': 'dummyhash2'
    }, follow_redirects=True)

    response = client.post(f'/instructors/reviews/{student.id}/{course_id}', data={
        'overall_rating': '5',
        'q1': '5',
        'q2': '4',
        'q3': '5',
        'q4': '5',
        'q5': '4',
        'comments': 'Outstanding TA!'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Review submitted successfully" in response.data

    # Confirm review saved
    with app.app_context():
        review = TAReview.query.filter_by(student_id=student.id, course_id=course_id).first()
        assert review is not None
        assert review.rating == 5
        assert review.content == "Outstanding TA!"
        assert review.review_details["timeliness"] == '5'
        assert review.review_details["recommendation"] == '5'
