import pytest
from flask_login import login_user
from app.models import (
    User,
    Course,
    TARequest,
    TAAssignment,
    TARequestStatus,
)
from app.extensions import security
from app import db

@pytest.fixture
def instructor_and_course(app):
    # ensure the "instructor" role exists
    instructor_role = security.datastore.find_or_create_role("instructor")
    db.session.commit()

    # seed an instructor user
    instr = User(
        firstname="Dr",
        lastname="Smith",
        email="smith@example.com",
        password="unused",
        fs_uniquifier="instrhex",
        active=True
    )
    instr.roles.append(instructor_role)
    db.session.add(instr)
    db.session.commit()

    # seed a course under that instructor
    course = Course(
        instructor_id=instr.id,
        course_code="COSC 499",
        title="Capstone",
        term="Summer",
        section="001",
        is_active=True
    )
    db.session.add(course)
    db.session.commit()

    # log in the instructor for protected routes
    with app.test_request_context():
        login_user(instr)

    return instr, course

def test_instructor_requests_and_dashboard(client, instructor_and_course):
    instr, course = instructor_and_course

    # submit a new TA request
    response = client.post(
        "/instructors/requests",
        data={
            "course_id": course.id,
            "numTAs": "2",
            "minGPA": "3.2",
            "minGrade": "A-",
            "howRecent": "Within 1 year",
            "academicLevel": "Year 4",
            "mustHaveTaken": "on",
            "hasTAdBefore": "on",
            "minRating": "4.2",
            "roles": ["Grading", "Office Hours"]
        },
        follow_redirects=True
    )
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "Grading" in html
    assert "4.2" in html

    # dashboard should show the new request
    dash = client.get("/instructors/dashboard")
    assert dash.status_code == 200
    dash_html = dash.get_data(as_text=True)
    assert "COSC 499" in dash_html
    assert TARequestStatus.Pending.value in dash_html

    # seed a TA and create an assignment
    ta_role = security.datastore.find_or_create_role("TA")
    db.session.commit()
    ta = User(
        firstname="Jane",
        lastname="Doe",
        email="jane.doe@example.com",
        password="unused",
        fs_uniquifier="tahex",
        active=True
    )
    ta.roles.append(ta_role)
    db.session.add(ta)
    db.session.commit()

    assign = TAAssignment(
        course_id=course.id,
        ta_id=ta.id,
        status="Accepted",
        is_active=True
    )
    db.session.add(assign)
    db.session.commit()

    # dashboard now lists the assigned TA
    dash2 = client.get("/instructors/dashboard")
    assert dash2.status_code == 200
    assert "Jane Doe" in dash2.get_data(as_text=True)