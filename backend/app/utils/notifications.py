import json
import logging
from typing import Dict, List, Optional
from fastapi import WebSocket
from sqlalchemy.orm import Session
from ..models.notification import Notification

logger = logging.getLogger("resq_backend.notifications")

class NotificationConnectionManager:
    """Manages active WebSocket clients for real-time cross-portal rescue alerts."""
    def __init__(self):
        self.active_connections: List[Dict] = []

    async def connect(self, websocket: WebSocket, role: Optional[str] = None, user_id: Optional[int] = None):
        await websocket.accept()
        self.active_connections.append({
            "ws": websocket,
            "role": role.upper() if role else None,
            "user_id": user_id
        })

    def disconnect(self, websocket: WebSocket):
        self.active_connections = [
            conn for conn in self.active_connections if conn["ws"] is not websocket
        ]

    async def broadcast_event(
        self,
        payload: dict,
        target_role: Optional[str] = None,
        target_user_id: Optional[int] = None
    ):
        dead = []
        message_str = json.dumps(payload)
        for conn in self.active_connections:
            match_role = (target_role is None) or (conn["role"] == target_role.upper()) or (conn["role"] == "ADMIN")
            match_user = (target_user_id is None) or (conn["user_id"] == target_user_id)
            if match_role or match_user:
                try:
                    await conn["ws"].send_text(message_str)
                except Exception:
                    dead.append(conn["ws"])
        for ws in dead:
            self.disconnect(ws)

manager = NotificationConnectionManager()

def create_notification(
    db: Session,
    title: str,
    message: str,
    category: str = "INFO",
    recipient_user_id: Optional[int] = None,
    recipient_role: Optional[str] = None,
    donation_id: Optional[int] = None,
    commit: bool = False
) -> Notification:
    """Stores a persistent notification in PostgreSQL."""
    notif = Notification(
        recipient_user_id=recipient_user_id,
        recipient_role=recipient_role.upper() if recipient_role else None,
        donation_id=donation_id,
        title=title,
        message=message,
        category=category
    )
    db.add(notif)
    if commit:
        try:
            db.commit()
            db.refresh(notif)
        except Exception as exc:
            logger.warning(f"Notification commit warning: {exc}")
            db.rollback()
    return notif
