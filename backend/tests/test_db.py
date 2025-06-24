import pytest
from flask import Flask
from datetime import date
from app import db, os
from app.models import Date

@pytest.fixture(scope="module")
def app():
    base_dir = os.path.abspath(os.path.dirname(__file__))
    template_path = os.path.abspath(os.path.join(base_dir, '../../app/templates'))

    app = Flask(__name__, template_folder=template_path)
    app.secret_key = 'test_secret_key'
    app.config['TESTING'] = True
    app.config['SERVER_NAME'] = 'localhost.localdomain'
    app.config['WTF_CSRF_ENABLED'] = False

    app.config['SQLALCHEMY_DATABASE_URI'] = (
        f"mysql+pymysql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
        f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_TEST_NAME')}"
    )

    with app.app_context():
        db.init_app(app)
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture(scope="module")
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
