import pytest
from datetime import date
from flask import url_for
from app import create_app, db
from app.models import Term, Course

@pytest.fixture
def client():
    # 1) Create app with testing config
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "WTF_CSRF_ENABLED": False
    })

    # 2) Push an application context and initialize the database
    ctx = app.app_context()
    ctx.push()
    db.create_all()

    # 3) Create the test client
    client = app.test_client()

    yield client  # tests run here

    # 4) Teardown: drop DB and pop the context
    db.drop_all()
    ctx.pop()
