# tests/test_instructor_extra.py

import pytest
import secrets
from flask import url_for
from app.models import (
    TARequest,
    TARequestStatus,
    InstructorRequestResponse,
    TAReview,
    User,
    UserRole,
)
from app.extensions import db
from datetime import date
from sqlalchemy import func

@pytest.fixture(autouse=True)
def login_instructor(client, sample_users):
    """Log in as the one sample instructor for most tests."""
    instructor = sample_users['instructor']
    client.post(
        '/login',
        data={'email': instructor.email, 'password': 'dummyhash2'},
        follow_redirects=True
    )
    return instructor


def test_requests_min_rating_validation(client, login_instructor, sample_course):
    """Invalid minRating (>5) should flash an error and redirect back."""
    course_id = sample_course['course'].id
    # Post with an out‐of‐bounds minRating
    data = {
        'course_id': str(course_id),
        'numTAs': '3',
        'minGPA': '3.0',
        'minGrade': 'A-',
        'howRecent': 'Within 1 year',
        'academicLevel': 'Year 4',
        'mustHaveTaken': 'on',
        'hasTAdBefore': 'on',
        'minRating': '10',           # <-- invalid
        'roles': ['Grading']
    }
    resp = client.post(
        f"/instructors/requests/{course_id}",
        data=data,
        follow_redirects=True
    )
    assert resp.status_code == 200
    assert b"Minimum TA rating must be between 1 and 5." in resp.data

def test_ta_reviews_get_and_ta_not_found(client, login_instructor, sample_course, sample_ta_assignment):
    """GET form for reviews, and 404 if TA not found."""
    course = sample_course['course']
    student = sample_ta_assignment.student
    # GET existing
    resp = client.get(f"/instructors/reviews/{student.id}/{course.id}")
    assert resp.status_code == 200
    assert b"<form" in resp.data
    assert b"name=\"overall_rating\"" in resp.data
    # GET non‐existent TA
    resp404 = client.get(f"/instructors/reviews/999/{course.id}")
    assert resp404.status_code == 404

def test_ta_profile_get_and_ta_not_found(client, login_instructor, sample_course, sample_ta_review):
    """GET TA profile shows comments & rating, and 404 if TA not found."""
    course = sample_course['course']
    review = sample_ta_review  # fixture with content "Good performance"
    student = review.student
    # GET existing
    resp = client.get(f"/instructors/profile/{student.id}/{course.id}")
    assert resp.status_code == 200
    # Should contain that review content
    assert b"Good performance" in resp.data
    # Also check avg rating is rendered (5)
    assert b"5" in resp.data
    # GET non‐existent TA
    resp404 = client.get(f"/instructors/profile/999/{course.id}")
    assert resp404.status_code == 404

def test_deactivate_and_complete_request_success(client, login_instructor, sample_course):
    """Instructor can deactivate and complete their own TARequest."""
    instructor = login_instructor
    course = sample_course['course']
    # Create one fresh TARequest
    with client.application.app_context():
        req = TARequest(
            instructor_id=instructor.id,
            course_id=course.id,
            status=TARequestStatus.Pending,
            is_active=True
        )
        db.session.add(req)
        db.session.commit()
        req_id = req.id

    # Deactivate
    resp = client.post(
        f"/instructors/requests/{req_id}/deactivate",
        follow_redirects=True
    )
    assert resp.status_code == 200
    assert b"Request deactivated." in resp.data
    with client.application.app_context():
        updated = TARequest.query.get(req_id)
        assert updated.is_active is False

    # Reset to active for complete
    with client.application.app_context():
        updated.is_active = True
        db.session.commit()

    # Complete
    resp2 = client.post(
        f"/instructors/requests/{req_id}/complete",
        follow_redirects=True
    )
    assert resp2.status_code == 200
    assert b"Request marked as completed." in resp2.data
    with client.application.app_context():
        done = TARequest.query.get(req_id)
        assert done.status == TARequestStatus.Filled
        assert done.is_active is False

def test_deactivate_and_complete_request_forbidden(client, sample_roles, sample_course, login_instructor):
    """
    An instructor may not deactivate/complete a TARequest they don't own
    (403), even if they have an instructor role.
    """
    # Create a second instructor
    with client.application.app_context():
        other = User(
            firstname="Other",
            lastname="Prof",
            email="other@ubc.ca",
            password="pass",
            fs_uniquifier=secrets.token_hex(16)
        )
        db.session.add(other)
        db.session.flush()
        db.session.add(UserRole(user_id=other.id, role_id=sample_roles['instructor'].id))
        # Make a request owned by *that* instructor
        req = TARequest(
            instructor_id=other.id,
            course_id=sample_course['course'].id,
            status=TARequestStatus.Pending,
            is_active=True
        )
        db.session.add(req)
        db.session.commit()
        foreign_req_id = req.id

    # Already logged in as the *first* instructor,
    # attempt to deactivate/complete the foreign request:
    resp = client.post(f"/instructors/requests/{foreign_req_id}/deactivate")
    assert resp.status_code == 403
    resp2 = client.post(f"/instructors/requests/{foreign_req_id}/complete")
    assert resp2.status_code == 403
