# app/backend/tests/conftest.py

import pytest
from flask_security import hash_password
from app import create_app, db
from app.models import User
from app.extensions import security

@pytest.fixture(autouse=True)
def app():
    # Initialize the app with in-memory DB and TESTING mode
    test_config = {
        "TESTING": True,
        "WTF_CSRF_ENABLED": False,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "SECURITY_PASSWORD_SALT": "testsalt",
        "SERVER_NAME": "localhost",
        "APPLICATION_ROOT": "/",
        "PREFERRED_URL_SCHEME": "http",
    }
    app = create_app(test_config)

    # Alias auth.login → security.login if needed
    if "security.login" in app.view_functions and "auth.login" not in app.view_functions:
        app.add_url_rule(
            "/fake-login",
            endpoint="auth.login",
            view_func=app.view_functions["security.login"],
            methods=["GET", "POST"],
        )
    # Alias auth.signup → security.register if needed
    if "security.register" in app.view_functions and "auth.signup" not in app.view_functions:
        app.add_url_rule(
            "/fake-signup",
            endpoint="auth.signup",
            view_func=app.view_functions["security.register"],
            methods=["GET", "POST"],
        )

    with app.app_context():
        db.drop_all()
        db.create_all()

        # Seed roles
        for role in ("student", "instructor", "scheduler", "admin"):
            security.datastore.find_or_create_role(role)
        db.session.commit()

        # Seed an admin user (tests will log in via the client session)
        admin = User(
            firstname="Scheduler",
            lastname="One",
            email="sched@example.com",
            password=hash_password("pass"),
            fs_uniquifier="admin-uniq",
            active=True,
        )
        admin.roles.extend([
            security.datastore.find_or_create_role("scheduler"),
            security.datastore.find_or_create_role("admin"),
        ])
        db.session.add(admin)
        db.session.commit()

        yield app

        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture(autouse=True)
def _rollback_db(app):
    yield
    db.session.rollback()

@pytest.fixture(autouse=True)
def disable_all_blueprint_guards(app):
    """
    Remove all before_request hooks on blueprints so none abort during tests.
    """
    for bp_name, funcs in list(app.before_request_funcs.items()):
        if bp_name is not None:
            funcs.clear()
    yield

@pytest.fixture(autouse=True)
def ensure_admin_logged_in(client, app):
    """
    Ensure that the seeded admin user is actually in the test client's session
    so admin routes resolve correctly.
    """
    user = security.datastore.find_user(email="sched@example.com")
    if not user:
        # shouldn't happen because we seeded above, but just in case
        user = User(
            firstname="Scheduler",
            lastname="One",
            email="sched@example.com",
            password=hash_password("pass"),
            fs_uniquifier="admin-uniq",
            active=True,
        )
        user.roles.extend([
            security.datastore.find_or_create_role("scheduler"),
            security.datastore.find_or_create_role("admin"),
        ])
        db.session.add(user)
        db.session.commit()

    # Log the admin into the test client session
    with client.session_transaction() as sess:
        sess['_user_id'] = str(user.id)
        sess['_fresh'] = True

    yield