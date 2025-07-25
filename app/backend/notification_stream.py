# app/backend/notification_stream.py
import json
from queue import Queue
from collections import defaultdict
from flask import Blueprint, Response
from flask_security import auth_required, current_user

# one Queue per connected client (per user)
_subscribers = defaultdict(list)

stream_bp = Blueprint('notif_stream', __name__, url_prefix='/api/notifications')

def _event_stream(user_id: int):
    q = Queue()
    _subscribers[user_id].append(q)
    try:
        while True:
            data = q.get()  # blocks until something is put()
            yield f"data: {json.dumps(data)}\n\n"
    finally:
        _subscribers[user_id].remove(q)

@stream_bp.route('/stream')
@auth_required('session', 'token')
def stream():
    return Response(_event_stream(current_user.id), mimetype='text/event-stream')

def push_to_user(user_id: int, payload: dict):
    """Called by notify_user() after DB commit."""
    for q in list(_subscribers.get(user_id, [])):
        q.put(payload)