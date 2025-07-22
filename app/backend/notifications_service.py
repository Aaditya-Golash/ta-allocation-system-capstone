from typing import Optional, List, Dict
from app.extensions import db
from app.models import Notification, User, Role

def notify_user(user_id: int, message: str, url: Optional[str] = None) -> int:
    n = Notification(user_id=user_id, message=message, url=url)
    db.session.add(n)
    db.session.commit()
    return n.id

def notify_role(role_name: str, message: str, url: Optional[str] = None) -> int:
    # Insert one notification per user in that role
    users = (User.query
                  .join(User.roles)
                  .filter(Role.name == role_name)
                  .all())
    if not users:
        return 0

    for u in users:
        db.session.add(Notification(user_id=u.id, message=message, url=url))
    db.session.commit()
    return len(users)

def fetch_latest(user_id: int, limit: int = 20) -> List[Dict]:
    q = (Notification.query
         .filter_by(user_id=user_id)
         .order_by(Notification.created_at.desc())
         .limit(limit))
    return [{
        "id": n.id,
        "message": n.message,
        "url": n.url,
        "created_at": n.created_at.isoformat(),
        "is_read": n.is_read
    } for n in q]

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