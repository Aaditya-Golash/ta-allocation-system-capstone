import pytest
from app import create_app, db
from app.models import User, UserRole, Course, TAAssignment, TARequest, InstructorRequestResponse, TARequestStatus
import secrets
from datetime import date


@pytest.fixture
def app():
    app = create_app({
        "TESTING": True,
        "WTF_CSRF_ENABLED": False,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
    })
    with app.app_context():
        db.create_all()

        # Create Instructor
        instructor = User(firstname="Alex", lastname="Smith", email="zzz@gmail.com", password="dummyhash2", fs_uniquifier=secrets.token_hex(16))
        db.session.add(instructor)
        db.session.flush()
        instructor_role = UserRole(user_id=instructor.id, role_id=2)
        db.session.add(instructor_role)

        # Create Course
        course = Course(instructor_id=instructor.id, course_code="COSC 101", title="Intro to CS", term="Winter", section="001")
        course_2 = Course(instructor_id=instructor.id, course_code="COSC 328", title="Network", term="Winter", section="001")
        course_3 = Course(instructor_id=instructor.id, course_code="COSC 499", title="Capstone", term="Winter", section="001")
        db.session.add_all([course, course_2, course_3])
        db.session.flush()

        # TA Request
        request = TARequest(course_id=course.id, instructor_id=instructor.id, status=TARequestStatus.Pending)
        db.session.add(request)
        db.session.flush()

        response_data = {
            "num_tas": "2",
            "min_gpa": "3.0",
            "min_grade": "B+",
            "how_recent": "Within 2 years",
            "academic_level": "Year 3",
            "must_have_taken": True,
            "has_tad_before": True,
            "min_rating": "4.0",
            "preferred_roles": ["Grading", "Office Hours"]
        }
        response = InstructorRequestResponse(request_id=request.id, r_question_id=1, r_responses_details=response_data)
        db.session.add(response)

        # Add TA
        ta = User(firstname="Jamie", lastname="Doe", email="xyz@gmail.com", password="password", fs_uniquifier=secrets.token_hex(16))
        db.session.add(ta)
        db.session.flush()

        # TA Assignment
        assignment_1 = TAAssignment(
            course_id=course.id,
            student_id=ta.id,
            status="Accepted",
            staff_email="ta@example.com",
            assignment_start_date=date(2025, 5, 1),
            assignment_end_date=date(2025, 8, 31)
        )
        db.session.add(assignment_1)

        db.session.commit()

        yield app, instructor.id, course_2.id
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    app, _, _ = app
    return app.test_client()


# ============ Dashboard ============
def test_instructor_dashboard(client):
    
    client.post('/login', data={
        'email': 'zzz@gmail.com',
        'password': 'dummyhash2'
    }, follow_redirects=True)

    response = client.get('/instructors/')
    assert response.status_code == 200
    # assert session.get('current_role') == 'instructor'
    assert b'Instructor Dashboard' in response.data


def test_non_instructor_access_denied(app, client):
    app, _, _ = app
    with app.app_context():
        student = User(firstname="Student",
                       lastname="User",
                       email="student@example.com",
                       password="pass",
                       fs_uniquifier=secrets.token_hex(16))
        db.session.add(student)
        db.session.flush()
        student_id = student.id
        student_role = UserRole(user_id=student.id, role_id=1)
        db.session.add(student_role)
        db.session.commit()

    client.post('/login', data={
        'email': 'student@example.com',
        'password': 'pass'
    }, follow_redirects=True)

    response = client.get(f'/instructors/?instructor_id={student_id}')
    assert response.status_code == 403


# ============ UR3.2 ============
def test_view_assigned_courses(app, client):
    app, instructor_id, _ = app
    # Login
    client.post('/login', data={
        'email': 'zzz@gmail.com',
        'password': 'dummyhash2'
    }, follow_redirects=True)

    response = client.get(f'/instructors/?instructor_id={instructor_id}')
    assert response.status_code == 200
    assert b'COSC 101' in response.data
    assert b"Intro to CS" in response.data
    assert b"COSC 499" in response.data
    assert b"Capstone" in response.data
    assert b"COSC 328" in response.data
    assert b"Network" in response.data

def test_dashboard_no_courses(app, client):
    app, _, _ = app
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


def test_instructor_request_status(app, client):
    app, instructor_id, _ = app
    # Login
    client.post('/login', data={
        'email': 'zzz@gmail.com',
        'password': 'dummyhash2'
    }, follow_redirects=True)


    response = client.get(f"/instructors/?instructor_id={instructor_id}")
    # # Check TA info
    assert b"Jamie Doe" in response.data
    assert b"No TAs assigned" in response.data
    # Check TA request info
    assert b"Pending" in response.data
    assert b"1/2" in response.data


def test_course_with_no_requests(app, client):
    app, instructor_id, _ = app
    # Login
    client.post('/login', data={
        'email': 'zzz@gmail.com',
        'password': 'dummyhash2'
    }, follow_redirects=True)

    response = client.get(f'/instructors/?instructor_id={instructor_id}')
    assert b"Not Requested" in response.data # Confirm that there is a course not requested


def test_instructor_requests_and_assignments(app, client):
    app, instructor_id, course_id = app
    # Login
    client.post('/login', data={
        'email': 'zzz@gmail.com',
        'password': 'dummyhash2'
    }, follow_redirects=True)

    # Submit form for request
    response = client.post(f"/instructors/requests/{course_id}", data={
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

    assert response.status_code == 200

    # Check Dashboard
    dash = client.get(f"/instructors/?instructor_id={instructor_id}")
    print(dash.data.decode())
    assert dash.status_code == 200
    assert b"COSC 328" in dash.data
    assert b"Pending" in dash.data
    assert b"0/5" in dash.data # Confirm TA is requested


    # Add a TA and simulate assignment
    ta = User(firstname="Jane", lastname="Doe", email="jadoe@gmail.com", password="password", fs_uniquifier=secrets.token_hex(16))
    db.session.add(ta)
    db.session.flush()
    db.session.add(TAAssignment(course_id=course_id, 
                                student_id=ta.id, status="Accepted", 
                                staff_email="ta2@example.com", 
                                assignment_start_date=date(2025, 5, 1),
                                assignment_end_date=date(2025, 8, 31)))
    dash = client.get(f"/instructors/?instructor_id={instructor_id}")
    assert b"Jane Doe" in dash.data
    assert b"1/5" in dash.data # confirm TA is assigned


def test_instructor_request_form_invalid_data(app, client):
    app, _, course_id = app
    # Login
    client.post('/login', data={
        'email': 'zzz@gmail.com',
        'password': 'dummyhash2'
    }, follow_redirects=True)

    # Missing required field (e.g. numTAs)
    response = client.post(f"/instructors/requests/{course_id}", data={
        "course_id": course_id,
        "minGPA": "3.2",  # missing numTAs
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b"Request TAs" in response.data  # Still on request page


def test_request_vs_update_links(app, client):
    app, instructor_id, course_id = app
    # Login
    client.post('/login', data={
        'email': 'zzz@gmail.com',
        'password': 'dummyhash2'
    }, follow_redirects=True)

    # No request for COSC 328 yet
    response = client.get(f"/instructors/?instructor_id={instructor_id}")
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

    response = client.get(f"/instructors/?instructor_id={instructor_id}")
    assert b"Update Request" in response.data


def test_update_existing_ta_request(app, client):
    app, instructor_id, course_id = app
    # Login
    client.post('/login', data={
        'email': 'zzz@gmail.com',
        'password': 'dummyhash2'
    }, follow_redirects=True)

    # First Request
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

    response = client.get(f"/instructors/?instructor_id={instructor_id}")
    assert b"0/5" in response.data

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
    response = client.get(f"/instructors/?instructor_id={instructor_id}")
    assert b"0/9" in response.data
