# test_admin_term_dates.py
import pytest
from app.models import Date
from app import db

def test_create_term(client):
    client.post('/login', data={
        'email': 'adm.tas31@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    data = {
        "year": "2029",
        "session": "Winter",
        "term": "T1",
        "term_name": "Winter T1 2029",
        "term-start-date": "2029-01-01",
        "term-end-date": "2029-04-30",
        "student-app-start-date": "2028-11-01",
        "student-app-end-date": "2028-12-15",
        "req-start-date": "2028-11-01",
        "req-end-date": "2028-12-15",
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    assert b"Term Winter T1 2029 saved successfully!" in response.data

    saved_term = db.session.query(Date).first()
    assert saved_term is not None
    assert saved_term.name == "Winter T1 2025"

def test_update_term(client):
    client.post('/login', data={
        'email': 'adm.tas31@gmail.com',
        'password': 'password'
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
        "app-end-date": "2025-12-15",
        "req-start-date": "2025-11-01",
        "req-end-date": "2025-12-15",
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    assert b"Term Winter T1 2026 updated successfully!" in response.data

    updated = db.session.query(Date).first()
    assert updated.is_active

def test_toggle_term_activation(client):
    client.post('/login', data={
        'email': 'adm.tas31@gmail.com',
        'password': 'password'
    }, follow_redirects=True)

    term = Date(
        name="Winter T1 2027",
        year=2027,
        session="Winter",
        term="T1",
        is_active=False
    )
    db.session.add(term)
    db.session.commit()

    response = client.post("/admin/manage-term", data={"term_id": str(term.id)}, follow_redirects=True)
    assert response.status_code == 200
    assert response.location == None
    assert b"activated successfully" in response.data

    updated = db.session.get(Date, term.id)
    assert updated.is_active

    # Toggle again
    response = client.post("/admin/manage-term", data={"term_id": str(term.id)}, follow_redirects=True)
    assert b"deactivated successfully" in response.data
    db.session.refresh(updated)
    assert not updated.is_active


def test_coordinator_create_term(client, sample_users):
    scheduler = sample_users['coordinator']
    client.post('/login', data={
        'email': scheduler.email,
        'password': "dummyhash3"
    }, follow_redirects=True)

    data = {
        "year": "2029",
        "session": "Winter",
        "term": "T1",
        "term_name": "Winter T1 2029",
        "term-start-date": "2029-01-01",
        "term-end-date": "2029-04-30",
        "student-app-start-date": "2028-11-01",
        "student-app-end-date": "2028-12-15",
        "req-start-date": "2028-11-01",
        "req-end-date": "2028-12-15",
    }
    response = client.post("/coordinator/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    assert b"Term Winter T1 2029 saved successfully!" in response.data

    saved_term = db.session.query(Date).first()
    assert saved_term is not None
    assert saved_term.name == "Winter T1 2025"
