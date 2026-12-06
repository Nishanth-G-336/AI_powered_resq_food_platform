from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import or_

from ..database import get_db, check_db_connection
from ..models.notification import Notification
from ..models.user import User
from .auth import get_current_user
from ..utils.notifications import manager
from ..utils.security import decode_access_token

router = APIRouter(prefix="/notifications", tags=["Real-Time Notifications"])

@router.get("", summary="Fetch real-time notifications for the authenticated user & role")
def list_notifications(
    unread_only: bool = Query(False),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    is_ok, msg = check_db_connection()
    if not is_ok:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=msg)

    user_role = (current_user.role or "").upper()
    query = db.query(Notification)
    if user_role != "ADMIN":
        query = query.filter(
            or_(
                Notification.recipient_user_id == current_user.id,
                Notification.recipient_role == user_role,
                Notification.recipient_role == "ALL"
            )
        )

    if unread_only:
        query = query.filter(Notification.is_read == False)

    items = query.order_by(Notification.created_at.desc()).limit(30).all()
    unread_count = sum(1 for n in items if not n.is_read)

    return {
        "unreadCount": unread_count,
        "items": [
            {
                "id": n.id,
                "title": n.title,
                "message": n.message,
                "category": n.category,
                "donationId": n.donation_id,
                "isRead": n.is_read,
                "createdAt": n.created_at.isoformat() if n.created_at else None
            }
            for n in items
        ]
    }

@router.post("/{notif_id}/read", summary="Mark a single notification as read")
def mark_notification_read(
    notif_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    notif = db.query(Notification).filter(Notification.id == notif_id).first()
    if not notif:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")
    notif.is_read = True
    db.commit()
    return {"success": True}

@router.post("/read-all", summary="Mark all visible notifications as read")
def mark_all_read(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    user_role = (current_user.role or "").upper()
    q = db.query(Notification).filter(Notification.is_read == False)
    if user_role != "ADMIN":
        q = q.filter(
            or_(
                Notification.recipient_user_id == current_user.id,
                Notification.recipient_role == user_role
            )
        )
    q.update({"is_read": True}, synchronize_session=False)
    db.commit()
    return {"success": True}

@router.websocket("/ws")
async def notifications_websocket(websocket: WebSocket, token: Optional[str] = Query(None)):
    role = None
    user_id = None
    if token:
        payload = decode_access_token(token)
        if payload:
            role = payload.get("role")
            try:
                user_id = int(payload.get("sub"))
            except (TypeError, ValueError):
                pass
    await manager.connect(websocket, role=role, user_id=user_id)
    try:
        while True:
            # Keep socket alive, echo ping/pong
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_text('{"type":"pong"}')
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception:
        manager.disconnect(websocket)
