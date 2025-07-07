import pytest
from flask import url_for
from app import create_app, db
from app.models import TARequest, InstructorRequestResponse, Course, User, TAAssignment, TARequestStatus

@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    with app.app_context():
        db.create_all()

        # Seed instructor
        instructor = User(id=1, full_name="Dr. Smith", role="Instructor")
        db.session.add(instructor)

        # Seed course
        course = Course(
            id=1,
            instructor_id=1,
            course_code="COSC 499",
            title="Capstone",
            term="Summer",
            section="001"
        )
        db.session.add(course)
        db.session.commit()

    with app.test_client() as client:
        yield client

def test_instructor_requests_and_dashboard(client):
    # Submit form
    response = client.post("/instructors/requests", data={
        "course_id": 1,
        "numTAs": "2",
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
    assert b"Grading" in response.data
    assert b"4.2" in response.data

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
