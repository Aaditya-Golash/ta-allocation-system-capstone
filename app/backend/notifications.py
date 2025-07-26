from flask import Blueprint, jsonify, request
from flask_security import login_required, current_user
from app.backend.notifications_service import (
    fetch_latest, mark_read, mark_all_read
)

notifications_bp = Blueprint('notifications', __name__, url_prefix='/api/notifications')

@notifications_bp.get('/')
@login_required
def get_notifications():
    limit = int(request.args.get('limit', 20))
    return jsonify(fetch_latest(current_user.id, limit))

@notifications_bp.post('/<int:notif_id>/read')
@login_required
def read_notification(notif_id):
    ok = mark_read(current_user.id, notif_id)
    return jsonify({"ok": ok})

@notifications_bp.post('/read-all')
@login_required
def read_all_notifications():
    count = mark_all_read(current_user.id)
    return jsonify({"ok": True, "count": count})