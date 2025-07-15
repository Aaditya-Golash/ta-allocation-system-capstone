# conftest.py
import pytest
from app import create_app, db
from app.models import Role

@pytest.fixture
def app():
    """Create and configure a new app instance for each test."""
    config = {
        "TESTING": True,
        "WTF_CSRF_ENABLED": False,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "SECURITY_PASSWORD_SALT": "test-salt-for-testing-only"
    }
    app = create_app(config)
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    """A test client for the app."""
    return app.test_client()

@pytest.fixture
def sample_roles(app):
    """Ensure the two basic roles exist."""
    if not Role.query.filter_by(name="student").first():
        db.session.add(Role(name="student"))
    if not Role.query.filter_by(name="instructor").first():
        db.session.add(Role(name="instructor"))
    db.session.commit()
    return Role.query.filter(Role.name.in_(["student", "instructor"])).all()

@pytest.fixture
def db_session(app):
    """Shortcut to the DB session."""
    yield db.session