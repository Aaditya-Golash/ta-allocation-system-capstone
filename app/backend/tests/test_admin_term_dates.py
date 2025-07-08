import pytest
from app.models import Date
from app import db

def test_create_term(client):
    # admin is auto-logged in via ensure_admin_logged_in fixture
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

    saved_term = Date.query.first()
    assert saved_term is not None
    assert saved_term.name == "Winter T1 2025"

def test_update_term(client):
    # clear any existing Winter T1 2026 to avoid UNIQUE key conflicts
    Date.query.filter_by(year=2026, session="Winter", term="T1").delete()
    db.session.commit()

    # seed existing, inactive term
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
        "term-start-date": "2026-09-01",
        "term-end-date": "2026-12-26",
        "app-start-date": "2025-11-01",
        "app-end-date": "2025-12-15"
    }
    response = client.post("/admin/term-dates", data=data, follow_redirects=True)
    assert response.status_code == 200
    assert b"updated successfully" in response.data

    updated = Date.query.first()
    # name should have been updated
    assert updated.name == "Winter T1 2026"

def test_toggle_term_activation(client):
    # clear any existing Winter T1 2025 to avoid UNIQUE key conflicts
    Date.query.filter_by(year=2025, session="Winter", term="T1").delete()
    db.session.commit()

    term = Date(
        name="Winter T1 2025",
        year=2025,
        session="Winter",
        term="T1",
        is_active=False
    )
    db.session.add(term)
    db.session.commit()

    # activate
    response = client.post("/admin/manage-term", data={"term_id": str(term.id)}, follow_redirects=True)
    assert response.status_code == 200
    assert b"activated successfully" in response.data

    updated = Date.query.get(term.id)
    assert updated.is_active

    # toggle off
    response = client.post("/admin/manage-term", data={"term_id": str(term.id)}, follow_redirects=True)
    assert b"deactivated successfully" in response.data
    db.session.refresh(updated)
    assert not updated.is_active