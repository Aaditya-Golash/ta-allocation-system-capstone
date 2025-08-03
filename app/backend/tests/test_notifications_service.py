# app/backend/tests/test_notifications_service.py

import pytest
from app.backend.notifications_service import (
    notify_user,
    fetch_latest,
    mark_read,
    mark_all_read,
)
from app.models import Notification
from app.extensions import db

def test_notify_user_creates_record(db_session, sample_users):
    """notify_user should insert a Notification row and return its id."""
    user = sample_users['student']
    nid = notify_user(user.id, "Test message", url="/test")
    db_session.flush()

    n = Notification.query.get(nid)
    assert n is not None
    assert n.user_id == user.id
    assert n.message == "Test message"
    assert n.url == "/test"
    assert not n.is_read


def test_fetch_latest_respects_limit(db_session, sample_users):
    """fetch_latest returns at most `limit` items drawn from created notifications."""
    user = sample_users['student']

    # seed 3 notifications
    messages = ["First", "Second", "Third"]
    for msg in messages:
        notify_user(user.id, msg)
    db_session.flush()

    # fetch only 2 back
    latest2 = fetch_latest(user.id, limit=2)
    assert len(latest2) == 2

    # both messages should be among the three we created (no extras)
    returned = {n["message"] for n in latest2}
    assert returned.issubset(set(messages))


def test_mark_read_updates_flag(db_session, sample_users):
    """mark_read should flip is_read=True for the given notification."""
    user = sample_users['student']
    nid = notify_user(user.id, "Read this")
    db_session.flush()

    # mark it read
    assert mark_read(user.id, nid) is True
    db_session.flush()

    # confirm via fetch_latest payload
    all_notes = fetch_latest(user.id, limit=10)
    entry = next(n for n in all_notes if n["id"] == nid)
    assert entry["is_read"] is True


def test_mark_all_read_clears_all_unread(db_session, sample_users):
    """mark_all_read should mark all unread for a user and return count ≥ the number changed."""
    user = sample_users['student']

    # seed two unread
    notify_user(user.id, "One")
    notify_user(user.id, "Two")
    db_session.flush()

    count = mark_all_read(user.id)
    assert count >= 2
    db_session.flush()

    # no unread remain
    remaining = fetch_latest(user.id, limit=10)
    assert all(n["is_read"] for n in remaining)
