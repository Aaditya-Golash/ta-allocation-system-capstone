import pytest
from datetime import date
from app import db
from app.models import Date

def test_date_insert_and_query(app):
    # Use the test app's context and in-memory DB
    with app.app_context():
        # Insert
        test_date = Date(
            name="Test Semester",
            academic_start=date(2025, 1, 1),
            academic_end=date(2025, 4, 30),
            application_start=date(2024, 11, 1),
            application_end=date(2024, 12, 15),
            coordinator_id=None,
        )
        db.session.add(test_date)
        db.session.commit()

        # Query
        fetched = Date.query.filter_by(name="Test Semester").first()
        assert fetched is not None
        assert fetched.name == "Test Semester"
        assert fetched.academic_start == date(2025, 1, 1)