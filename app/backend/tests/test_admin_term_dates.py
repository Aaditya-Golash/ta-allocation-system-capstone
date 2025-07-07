import pytest
from app import create_app, db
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

def test_create_term(client):

    client.post('/login', data={
        'email': 'jkl@gmail.com',
        'password': 'dummyhash4'
    }, follow_redirects=True)

    data = {
        "year": "2025",
        "session": "Winter",
        "term": "T1",
        "term_name": "Winter T1 2025",
        "term-start-date": "2025-01-01",
        "term-end-date": "2025-04-30",
        "app-start-date": "2024-11-01",
        "app-end-date": "2024-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    assert b"saved successfully" in response.data

    saved_term = db.session.query(Date).first()
    assert saved_term is not None
    assert saved_term.name == "Winter T1 2025"

def test_update_term(client):

    client.post('/login', data={
        'email': 'jkl@gmail.com',
        'password': 'dummyhash4'
    }, follow_redirects=True)

    term = Date(
        name="Winter T1 2026",
        year=2026,
        session="Winter",
        term="T1",
        is_active=False
    )
    db.session.add(term)
    db.session.commit()

    data = {
        "year": "2026",
        "session": "Winter",
        "term": "T1",
        "term_name": "Winter T1 2026",
        "term-start-date": "2026-9-01",
        "term-end-date": "2026-12-26",
        "app-start-date": "2025-11-01",
        "app-end-date": "2025-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    assert b"updated successfully" in response.data

    updated = db.session.query(Date).first()
    assert updated.is_active

def test_toggle_term_activation(client):

    client.post('/login', data={
        'email': 'jkl@gmail.com',
        'password': 'dummyhash4'
    }, follow_redirects=True)

    term = Date(
        name="Winter T1 2025",
        year=2025,
        session="Winter",
        term="T1",
        is_active=False
    )
    db.session.add(term)
    db.session.commit()

    response = client.post("/admin/manage-term", data={"term_id": str(term.id)}, follow_redirects=True)
    assert response.status_code == 200
    assert b"activated successfully" in response.data

    updated = db.session.get(Date, term.id)
    assert updated.is_active

    # Toggle again
    response = client.post("/admin/manage-term", data={"term_id": str(term.id)}, follow_redirects=True)
    assert b"deactivated successfully" in response.data
    db.session.refresh(updated)
    assert not updated.is_active
