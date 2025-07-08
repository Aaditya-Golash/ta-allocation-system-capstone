import pytest
from app import create_app, db
from app.models import User, Course, TAAssignment, LabSchedule, TARequest, InstructorRequestResponse, TARequestStatus
import secrets
from datetime import date, time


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
        db.session.flush()  # So we get `instructor.id`

        # Create Course
        course = Course(instructor_id=instructor.id, course_code="COSC 101", title="Intro to CS", term="Winter", section="001")
        db.session.add(course)
        db.session.flush()

        # Add TA
        ta = User(firstname="Jamie", lastname="Doe", email="xyz@gmail.com", password="password", fs_uniquifier=secrets.token_hex(16))
        db.session.add(ta)
        db.session.flush()

        # TA Assignment
        assignment = TAAssignment(
            course_id=course.id,
            student_id=ta.id,
            status="Accepted",
            staff_email="ta@example.com",
            assignment_start_date=date(2025, 5, 1),
            assignment_end_date=date(2025, 8, 31)
        )
        db.session.add(assignment)

        # Lab Schedule
        lab = LabSchedule(course_id=course.id, section="L1", day_of_week="Monday", start_time=time(10, 0), end_time=time(11, 0))
        db.session.add(lab)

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
        db.session.commit()

        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


# ============ Dashboard ============
def test_instructor_dashboard(client):

    client.post('/login', data={
        'email': 'def@gmail.com',
        'password': 'dummyhash2'
    }, follow_redirects=True)

    response = client.get('/instructors/')
    assert response.status_code == 200
    assert b'Dashboard' in response.data


def test_instructor_dashboard_displays_course_and_request_status(client):
    client.post('/login', data={
        'email': 'def@gmail.com',
        'password': 'dummyhash2'
    }, follow_redirects=True)


    response = client.get("/instructors/?instructor_id=9")
    assert response.status_code == 200

    # Check course info
    assert b"COSC 101" in response.data
    assert b"Intro to CS" in response.data

    # Check TA info
    assert b"Jamie Doe" in response.data

    # Check TA request info
    assert b"Pending" in response.data
    assert b"2" in response.data


def test_instructor_requests_and_dashboard(client):
    client.post('/login', data={
        'email': 'def@gmail.com',
        'password': 'dummyhash2'
    }, follow_redirects=True)

    # Submit form
    response = client.post("/instructors/requests/4", data={
        "course_id": 1,
        "numTAs": "2",
        "minGPA": "3.2",
        "minGrade": "A-",
        "howRecent": "Within 1 year",
        "academicLevel": "Year 4",
        "mustHaveTaken": "on",
        "hasTAdBefore": "on",
        "minRating": "4.2",
        "preferred_roles": ["Grading", "Office Hours"]
    }, follow_redirects=True)

    assert response.status_code == 200

    # Dashboard
    dash = client.get("/instructors/dashboard")
    assert dash.status_code == 200
    assert b"COSC 499" in dash.data
    assert b"Pending" in dash.data

    # Add a TA and simulate assignment
    with db.session.begin():
        ta = User(id=2, full_name="Jane Doe", role="TA")
        db.session.add(ta)
        db.session.add(TAAssignment(course_id=1, ta_id=2, status="Accepted"))

    dash = client.get("/instructors/dashboard")
    assert b"Jane Doe" in dash.data