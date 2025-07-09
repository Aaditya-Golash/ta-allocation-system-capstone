import pytest
from app import create_app, db
from app.models import User, UserRole, Course, TAAssignment, LabSchedule, TARequest, InstructorRequestResponse, TARequestStatus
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
        db.session.flush()
        instructor_role = UserRole(user_id=instructor.id, role_id=2)
        db.session.add(instructor_role)

        # Create Course
        course = Course(instructor_id=instructor.id, course_code="COSC 101", title="Intro to CS", term="Winter", section="001")
        course_2 = Course(instructor_id=instructor.id, course_code="COSC 499", title="Capstone", term="Winter", section="001")
        db.session.add(course, course_2)
        db.session.flush()

        yield app, instructor.id
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    app, _ = app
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

def test_view_assigned_courses(app, client):
    app, instructor_id = app
    client.post('/login', data={
        'email': 'zzz@gmail.com',
        'password': 'dummyhash2'
    }, follow_redirects=True)

    response = client.get(f'/instructors/?instructor_id={instructor_id}')
    assert b'COSC 101' in response.data
    assert b"Intro to CS" in response.data
    assert b"COSC 499" in response.data
    assert b"Capstone" in response.data



# def test_instructor_dashboard_displays_course_and_request_status(client):
#     client.post('/login', data={
#         'email': 'def@gmail.com',
#         'password': 'dummyhash2'
#     }, follow_redirects=True)


#     response = client.get("/instructors/?instructor_id=9")
#     assert response.status_code == 200

#     # Check course info
#     assert b"COSC 101" in response.data
#     assert b"Intro to CS" in response.data
#     assert b"COSC 499" in response.data
#     assert b"Capstone" in response.data

#     # Check TA info
#     assert b"Jamie Doe" in response.data

#     # Check TA request info
#     assert b"Pending" in response.data
#     assert b"2" in response.data


# # def test_instructor_requests_and_dashboard(client):
# #     client.post('/login', data={
# #         'email': 'def@gmail.com',
# #         'password': 'dummyhash2'
# #     }, follow_redirects=True)

# #     # Submit form
# #     response = client.post("/instructors/requests/4", data={
# #         "course_id": 1,
# #         "numTAs": "2",
# #         "minGPA": "3.2",
# #         "minGrade": "A-",
# #         "howRecent": "Within 1 year",
# #         "academicLevel": "Year 4",
# #         "mustHaveTaken": "on",
# #         "hasTAdBefore": "on",
# #         "minRating": "4.2",
# #         "preferred_roles": ["Grading", "Office Hours"]
# #     }, follow_redirects=True)

# #     assert response.status_code == 200

# #     # Dashboard
# #     dash = client.get("/instructors/")
# #     assert dash.status_code == 200
# #     assert b"COSC 499" in dash.data
# #     assert b"Pending" in dash.data

# #     # Add a TA and simulate assignment
# #     with db.session.begin():
# #         ta = User(id=2, full_name="Jane Doe", role="TA")
# #         db.session.add(ta)
# #         db.session.add(TAAssignment(course_id=1, ta_id=2, status="Accepted"))

# #     dash = client.get("/instructors/")
# #     assert b"Jane Doe" in dash.data