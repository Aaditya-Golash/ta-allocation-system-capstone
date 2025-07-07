import pytest
from flask import Flask
from datetime import date
from app import db, create_app
from app.models import Date


@pytest.fixture
def app():
    app = create_app({
        "TESTING": True,
        "WTF_CSRF_ENABLED": False,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "SECURITY_PASSWORD_SALT": "testsalt",
    })
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture(scope="function")
def db_session(app):
    with app.app_context():
        yield db.session

def test_date_insert_and_query(db_session):
    # Insert
    test_date = Date(
        name="Test Semester",
        academic_start=date(2025, 1, 1),
        academic_end=date(2025, 4, 30),
        application_start=date(2024, 11, 1),
        application_end=date(2024, 12, 15),
        coordinator_id=None,
    )
    db_session.add(test_date)
    db_session.commit()

    # Query
    fetched = Date.query.filter_by(name="Test Semester").first()
    assert fetched is not None
    assert fetched.name == "Test Semester"
    assert fetched.academic_start == date(2025, 1, 1)
