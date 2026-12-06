import logging
from typing import Optional
from sqlalchemy.orm import Session
from ..models.audit_log import AuditLog
from ..models.user import User

logger = logging.getLogger("resq_backend.audit")

def record_audit_log(
    db: Session,
    action: str,
    details: str,
    user: Optional[User] = None,
    donation_id: Optional[int] = None,
    commit: bool = False
) -> AuditLog:
    """Persists an immutable audit trail event into PostgreSQL audit_logs."""
    entry = AuditLog(
        user_id=user.id if user else None,
        user_email=user.email if user else "SYSTEM_WORKER",
        user_role=user.role if user else "SYSTEM",
        donation_id=donation_id,
        action=action,
        details=details
    )
    db.add(entry)
    if commit:
        try:
            db.commit()
            db.refresh(entry)
        except Exception as exc:
            logger.warning(f"Audit log commit warning: {exc}")
            db.rollback()
    return entry
