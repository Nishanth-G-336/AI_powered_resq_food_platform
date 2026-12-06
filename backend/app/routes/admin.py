from typing import Optional
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from ..database import get_db, check_db_connection
from ..models.user import User
from ..models.donation import Donation
from ..models.audit_log import AuditLog
from ..schemas.user import UserResponse
from ..schemas.donation import DonationResponse
from .auth import get_current_user
from ..utils.audit import record_audit_log
from ..utils.worker import run_escalation_and_expiry_sweep

router = APIRouter(prefix="/admin", tags=["Admin Operations"])

def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Ensure the requesting user has the ADMIN role."""
    if (current_user.role or "").upper() != "ADMIN":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access restricted to platform administrators"
        )
    return current_user

@router.get("/metrics", summary="Get platform-wide operational and impact metrics")
def get_platform_metrics(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    is_connected, msg = check_db_connection()
    if not is_connected:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database is offline: {msg}"
        )

    total_donations = db.query(Donation).count()
    posted_count = db.query(Donation).filter(Donation.status == "Posted").count()
    matched_count = db.query(Donation).filter(Donation.status == "Matched").count()
    in_transit_count = db.query(Donation).filter(Donation.status == "Picked Up").count()
    delivered_count = db.query(Donation).filter(Donation.status == "Delivered").count()
    cancelled_count = db.query(Donation).filter(Donation.status == "Cancelled").count()
    expired_count = db.query(Donation).filter(Donation.status == "Expired").count()

    total_users = db.query(User).count()
    donor_count = db.query(User).filter(User.role == "DONOR").count()
    ngo_count = db.query(User).filter(User.role == "NGO").count()
    volunteer_count = db.query(User).filter(User.role == "VOLUNTEER").count()
    admin_count = db.query(User).filter(User.role == "ADMIN").count()

    total_delivered_quantity = db.query(func.sum(Donation.quantity)).filter(
        Donation.status == "Delivered"
    ).scalar() or 0.0

    meals_provided = int(total_delivered_quantity * 2.5) + (delivered_count * 30)
    co2_saved_kg = round(float(total_delivered_quantity) * 2.5 + (delivered_count * 15.0), 1)

    return {
        "donations": {
            "total": total_donations,
            "posted": posted_count,
            "matched": matched_count,
            "inTransit": in_transit_count,
            "delivered": delivered_count,
            "cancelled": cancelled_count,
            "expired": expired_count,
            "activeMissions": posted_count + matched_count + in_transit_count
        },
        "users": {
            "total": total_users,
            "donors": donor_count,
            "ngos": ngo_count,
            "volunteers": volunteer_count,
            "admins": admin_count
        },
        "impact": {
            "totalDeliveredQuantity": float(total_delivered_quantity),
            "estimatedMealsProvided": meals_provided,
            "co2EmissionsSavedKg": co2_saved_kg
        },
        "system": {
            "databaseStatus": "connected",
            "databaseTarget": "PostgreSQL 18 (resq_db)",
            "apiStatus": "operational",
            "backgroundWorker": "active (60s escalation sweep)",
            "serverTime": datetime.now(timezone.utc).isoformat()
        }
    }

@router.get("/users", summary="List all users with optional role and search filtering")
def list_users(
    role: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    is_connected, msg = check_db_connection()
    if not is_connected:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database is offline: {msg}"
        )

    query = db.query(User)
    if role and role.upper() != "ALL":
        query = query.filter(User.role == role.upper())

    if search:
        search_fmt = f"%{search.strip()}%"
        query = query.filter(
            (User.full_name.ilike(search_fmt)) |
            (User.email.ilike(search_fmt)) |
            (User.organization_name.ilike(search_fmt))
        )

    users = query.order_by(User.id.asc()).all()
    return [UserResponse.model_validate(u) for u in users]

@router.post("/users/{user_id}/toggle-status", summary="Toggle user active status")
def toggle_user_status(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    is_connected, msg = check_db_connection()
    if not is_connected:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database is offline: {msg}"
        )

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    user.is_active = not user.is_active
    status_str = "activated" if user.is_active else "deactivated"

    record_audit_log(
        db,
        action="USER_STATUS_TOGGLED",
        details=f"Admin toggled user {user.email} status to {status_str}.",
        user=current_user
    )

    db.commit()
    db.refresh(user)

    return {
        "success": True,
        "message": f"User {user.full_name} ({user.email}) has been {status_str}.",
        "user": UserResponse.model_validate(user)
    }

@router.get("/donations", summary="Global audit log of all donations")
def list_all_donations(
    status_filter: Optional[str] = Query(None, alias="status"),
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    is_connected, msg = check_db_connection()
    if not is_connected:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database is offline: {msg}"
        )

    query = db.query(Donation)
    if status_filter and status_filter != "All":
        query = query.filter(Donation.status == status_filter)

    if search:
        search_fmt = f"%{search.strip()}%"
        query = query.filter(
            (Donation.food_type.ilike(search_fmt)) |
            (Donation.pickup_location.ilike(search_fmt)) |
            (Donation.matched_ngo.ilike(search_fmt)) |
            (Donation.assigned_volunteer.ilike(search_fmt))
        )

    donations = query.order_by(Donation.created_at.desc()).all()
    return [DonationResponse.model_validate(d) for d in donations]

@router.delete("/donations/{donation_id}", summary="Administrative override to delete a donation")
def delete_donation(
    donation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    is_connected, msg = check_db_connection()
    if not is_connected:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database is offline: {msg}"
        )

    donation = db.query(Donation).filter(Donation.id == donation_id).first()
    if not donation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Donation not found")

    food_desc = f"{donation.quantity} {donation.unit} {donation.food_type}"
    db.delete(donation)
    record_audit_log(
        db,
        action="ADMIN_DONATION_DELETED",
        details=f"Admin removed Donation #{donation_id} ({food_desc}).",
        user=current_user
    )
    db.commit()
    return {"success": True, "message": f"Donation #{donation_id} removed by administrator."}

@router.get("/audit-logs", summary="Fetch persistent immutable system audit log events")
def get_audit_logs(
    limit: int = Query(50, ge=1, le=200),
    action: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    query = db.query(AuditLog)
    if action:
        query = query.filter(AuditLog.action == action)
    entries = query.order_by(AuditLog.created_at.desc()).limit(limit).all()
    return [
        {
            "id": e.id,
            "userId": e.user_id,
            "userEmail": e.user_email,
            "userRole": e.user_role,
            "donationId": e.donation_id,
            "action": e.action,
            "details": e.details,
            "createdAt": e.created_at.isoformat() if e.created_at else None
        }
        for e in entries
    ]

@router.post("/run-escalation-sweep", summary="Manually trigger automated radius expansion, inactivity reroute, and expiry sweep")
def trigger_escalation_sweep(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    result = run_escalation_and_expiry_sweep(db)
    record_audit_log(
        db,
        action="ADMIN_SWEEP_TRIGGERED",
        details=f"Manual sweep executed: expired={result['expired_count']}, expanded={result['radius_expanded_count']}, rerouted={result['auto_rerouted_count']}.",
        user=current_user,
        commit=True
    )
    return {"success": True, "summary": result}
