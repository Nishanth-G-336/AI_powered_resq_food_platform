from typing import List, Optional
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from ..database import get_db, check_db_connection
from ..models.donation import Donation
from ..models.user import User
from ..schemas.donation import DonationCreate, DonationResponse, DonationCancelRequest
from ..ai.freshness import estimate_freshness
from .auth import get_current_user, require_roles
from ..utils.audit import record_audit_log
from ..utils.notifications import create_notification

router = APIRouter(prefix="/donations", tags=["Donations"])

def _serialize_donation_for_role(d: Donation, role: str) -> DonationResponse:
    """Hides handover_otp from donors/volunteers until final handover confirmation."""
    resp = DonationResponse.model_validate(d)
    if role.upper() not in ("NGO", "ADMIN") and d.status != "Delivered":
        resp.handover_otp = None
    return resp

@router.get("", response_model=List[DonationResponse], summary="List food donations scoped by user role")
def list_donations(
    status_filter: Optional[str] = Query(None, alias="status", description="Filter by status (e.g. Posted, Matched, Delivered)"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    is_connected, msg = check_db_connection()
    if not is_connected:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database is offline: {msg}. Please check your PostgreSQL connection in .env."
        )

    role = (current_user.role or "").upper()
    query = db.query(Donation)
    if role == "DONOR":
        query = query.filter(Donation.donor_id == current_user.id)
    elif role == "NGO":
        query = query.filter(
            (Donation.ngo_id == current_user.id) | (Donation.status == "Posted")
        )
    elif role == "VOLUNTEER":
        query = query.filter(
            (Donation.volunteer_id == current_user.id) | (Donation.status.in_(["Matched", "Picked Up"]))
        )

    if status_filter:
        query = query.filter(Donation.status == status_filter)

    items = query.order_by(Donation.created_at.desc()).all()
    return [_serialize_donation_for_role(d, role) for d in items]

@router.post("", response_model=DonationResponse, status_code=status.HTTP_201_CREATED, summary="Create a new food donation")
def create_donation(
    payload: DonationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("DONOR", "ADMIN"))
):
    is_connected, msg = check_db_connection()
    if not is_connected:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database is offline: {msg}. Please check your PostgreSQL connection in .env."
        )

    freshness_val = payload.freshness_estimate
    urgency_val = payload.urgency_score

    if not freshness_val or urgency_val is None:
        try:
            freshness_res = estimate_freshness(
                food_type=payload.food_type,
                category=payload.predicted_category,
                storage_condition=payload.storage_condition or "ambient",
                cooked_at=payload.cooked_at,
                hours_since_cooked=payload.hours_since_cooked,
                expiry_time=payload.expiry_time
            )
            if not freshness_val:
                freshness_val = f"{freshness_res['freshness_label']} ({freshness_res['freshness_score']}%) — ~{freshness_res['safe_window_hours']}h safe window"
            if urgency_val is None:
                urgency_val = freshness_res['urgency_score']
        except Exception:
            if not freshness_val:
                freshness_val = "Pending Physical Inspection"
            if urgency_val is None:
                urgency_val = 75

    # Default initial radius tier (expands to 25km immediately if critically urgent)
    init_radius = 25.0 if (urgency_val or 75) >= 85 else 5.0

    new_donation = Donation(
        donor_id=current_user.id,
        food_type=payload.food_type,
        quantity=payload.quantity,
        unit=payload.unit,
        pickup_location=payload.pickup_location or current_user.address,
        pickup_lat=payload.pickup_lat if payload.pickup_lat is not None else (current_user.lat or 13.0418),
        pickup_lng=payload.pickup_lng if payload.pickup_lng is not None else (current_user.lng or 80.2341),
        expiry_time=payload.expiry_time,
        notes=payload.notes,
        image_url=payload.image_url,
        predicted_category=payload.predicted_category,
        freshness_estimate=freshness_val,
        urgency_score=urgency_val,
        search_radius_km=init_radius,
        status="Posted"
    )
    db.add(new_donation)
    db.commit()
    db.refresh(new_donation)

    donor_label = current_user.organization_name or current_user.full_name
    record_audit_log(
        db,
        action="DONATION_CREATED",
        details=f"{donor_label} posted {new_donation.quantity} {new_donation.unit} of {new_donation.food_type} (Urgency {urgency_val}, Radius {init_radius} km).",
        user=current_user,
        donation_id=new_donation.id
    )
    create_notification(
        db,
        title="New Food Surplus Available Nearby",
        message=f"{donor_label} posted {new_donation.quantity} {new_donation.unit} of {new_donation.food_type} ({new_donation.pickup_location or 'Nearby'}).",
        category="MATCH",
        recipient_role="NGO",
        donation_id=new_donation.id
    )
    db.commit()

    return _serialize_donation_for_role(new_donation, current_user.role)

@router.get("/{donation_id}", response_model=DonationResponse, summary="Get single donation by ID")
def get_donation(
    donation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    is_connected, msg = check_db_connection()
    if not is_connected:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database is offline: {msg}. Please check your PostgreSQL connection in .env."
        )

    donation = db.query(Donation).filter(Donation.id == donation_id).first()
    if not donation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Donation not found")

    role = (current_user.role or "").upper()
    if role == "DONOR" and donation.donor_id and donation.donor_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to inspect another donor's donation")

    return _serialize_donation_for_role(donation, role)

@router.post("/{donation_id}/cancel", summary="Donor cancels food donation before transit")
def cancel_donation(
    donation_id: int,
    payload: Optional[DonationCancelRequest] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("DONOR", "ADMIN"))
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

    if (current_user.role or "").upper() == "DONOR" and donation.donor_id and donation.donor_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot cancel another donor's donation.")

    if donation.status == "Delivered":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot cancel: food donation has already been delivered."
        )

    if donation.status == "Picked Up":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot cancel: courier has already collected the food and is en route. Please contact courier or support directly."
        )

    if donation.status == "Cancelled":
        return {
            "success": True,
            "message": f"Donation {donation_id} was already cancelled.",
            "status": "Cancelled"
        }

    previous_status = donation.status
    previous_ngo = donation.matched_ngo
    previous_volunteer = donation.assigned_volunteer
    prev_ngo_id = donation.ngo_id
    prev_vol_id = donation.volunteer_id

    reason_str = payload.reason if payload and payload.reason else "Cancelled by donor"
    donation.status = "Cancelled"
    donation.notes = f"{donation.notes or ''} [CANCELLED: {reason_str}]".strip()
    donation.updated_at = datetime.now(timezone.utc)

    record_audit_log(
        db,
        action="DONATION_CANCELLED",
        details=f"Donation #{donation.id} cancelled from '{previous_status}'. Reason: {reason_str}.",
        user=current_user,
        donation_id=donation.id
    )

    if prev_ngo_id or previous_ngo:
        create_notification(
            db,
            title="Matched Donation Cancelled by Donor",
            message=f"Donation #{donation.id} ({donation.food_type}) was cancelled by the donor: {reason_str}.",
            category="ALERT",
            recipient_user_id=prev_ngo_id,
            recipient_role="NGO",
            donation_id=donation.id
        )

    if prev_vol_id or previous_volunteer:
        create_notification(
            db,
            title="Pickup Cancelled by Donor",
            message=f"Assigned pickup #{donation.id} ({donation.food_type}) has been cancelled. Stand down from pickup.",
            category="ALERT",
            recipient_user_id=prev_vol_id,
            recipient_role="VOLUNTEER",
            donation_id=donation.id
        )

    db.commit()
    db.refresh(donation)

    return {
        "success": True,
        "message": f"Donation {donation_id} has been cancelled successfully by donor.",
        "donationId": donation.id,
        "previousStatus": previous_status,
        "newStatus": donation.status,
        "reason": reason_str,
        "cancelledAt": datetime.now(timezone.utc).isoformat(),
        "notifiedParties": [p for p in [previous_ngo, previous_volunteer] if p]
    }
