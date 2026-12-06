from datetime import datetime, timezone
from fastapi import APIRouter
from ..config import settings
from ..database import check_db_connection

router = APIRouter(tags=["Health & Diagnostics"])

@router.get("/health", summary="System Health & Database Connection Probe")
def get_health():
    is_connected, db_msg = check_db_connection()
    return {
        "status": "online",
        "service": "ResQ Food Backend API",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "environment": settings.ENVIRONMENT,
        "database": {
            "status": "connected" if is_connected else "disconnected",
            "message": db_msg,
            "target": settings.DATABASE_URL.split("@")[-1] if "@" in settings.DATABASE_URL else "configured"
        }
    }
