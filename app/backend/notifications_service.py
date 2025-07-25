from typing import Optional, List, Dict
from datetime import timezone
from zoneinfo import ZoneInfo

from app.extensions import db
from app.models import Notification, User, Role
from app.backend.notification_stream import push_to_user

# Fallback TZ if user-specific one isn't stored
DEFAULT_TZ = ZoneInfo("America/Vancouver")


def _get_user_tz(user: User) -> ZoneInfo:
    """
    Return the user's timezone.
    If you add a `timezone` column to User, use that.
    Otherwise, fallback to DEFAULT_TZ.
    """
    tz_name = getattr(user, "timezone", None)
    try:
        return ZoneInfo(tz_name) if tz_name else DEFAULT_TZ
    except Exception:
        return DEFAULT_TZ


def _to_local_iso(dt, tz: ZoneInfo) -> str:
    """Ensure dt is treated as UTC if naive, then convert to tz and isoformat."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(tz).isoformat()


def _serialize_notification(n: Notification, tz: ZoneInfo) -> Dict:
    return {
        "id": n.id,
        "message": n.message,
        "url": n.url,
        "created_at": _to_local_iso(n.created_at, tz),
        "is_read": n.is_read
    }


def notify_user(user_id: int, message: str, url: Optional[str] = None) -> int:
    n = Notification(user_id=user_id, message=message, url=url)
    db.session.add(n)
    db.session.commit()

    # Push live update to connected client(s)
    user = User.query.get(user_id)
    tz = _get_user_tz(user) if user else DEFAULT_TZ
    push_to_user(user_id, _serialize_notification(n, tz))

    return n.id


def notify_role(role_name: str, message: str, url: Optional[str] = None) -> int:
    # Insert one notification per user in that role
    users = (User.query
                  .join(User.roles)
                  .filter(Role.name == role_name)
                  .all())
    if not users:
        return 0

    created = []
    for u in users:
        n = Notification(user_id=u.id, message=message, url=url)
        db.session.add(n)
        created.append((u, n))

    db.session.commit()

    # Push to each user after commit
    for u, n in created:
        tz = _get_user_tz(u)
        push_to_user(u.id, _serialize_notification(n, tz))

    return len(users)


def fetch_latest(user_id: int, limit: int = 20) -> List[Dict]:
    user = User.query.get(user_id)
    tz = _get_user_tz(user) if user else DEFAULT_TZ

    q = (Notification.query
         .filter_by(user_id=user_id)
         .order_by(Notification.created_at.desc())
         .limit(limit))

    return [_serialize_notification(n, tz) for n in q]


def mark_read(user_id: int, notif_id: int) -> bool:
    n = Notification.query.filter_by(id=notif_id, user_id=user_id).first()
    if not n:
        return False
    n.is_read = True
    db.session.commit()
    return True


def mark_all_read(user_id: int) -> int:
    count = (Notification.query
             .filter_by(user_id=user_id, is_read=False)
             .update({"is_read": True}))
    db.session.commit()
    return count