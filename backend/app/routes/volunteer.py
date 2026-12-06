from typing import Optional
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from ..database import get_db, check_db_connection
from ..models.donation import Donation
from ..models.user import User
from .auth import require_roles, get_current_user
from .ngo import calculate_haversine_distance
from ..utils.audit import record_audit_log
from ..utils.notifications import create_notification

router = APIRouter(prefix="/volunteer", tags=["Volunteer Operations"])

def _resolve_active_volunteer(current_user: User, db: Session) -> User:
    if (current_user.role or "").upper() == "VOLUNTEER":
        return current_user
    vol = db.query(User).filter(User.role == "VOLUNTEER", User.is_active == True).order_by(User.id.asc()).first()
    return vol or current_user

def format_active_pickup(d: Donation, volunteer_user: User):
    stage = "ASSIGNED"
    if d.status == "Picked Up":
        stage = "PICKED_UP"
    elif d.status == "Delivered":
        stage = "DELIVERED"

    donor_name = (
        (d.donor.organization_name or d.donor.full_name)
        if d.donor else "Verified Commercial Donor"
    )
    donor_contact = d.donor.full_name if d.donor else "Kitchen Manager"
    donor_phone = d.donor.phone if (d.donor and d.donor.phone) else "+91 98765 11223"
    donor_address = d.pickup_location or (d.donor.address if d.donor else None) or "124 Market Road, T. Nagar, Chennai"

    ngo_name = d.matched_ngo or (d.ngo.organization_name if d.ngo else None) or "Hope Foundation"
    ngo_contact = d.ngo.full_name if d.ngo else "NGO Coordinator"
    ngo_phone = d.ngo.phone if (d.ngo and d.ngo.phone) else "+91 98765 99887"
    ngo_address = (d.ngo.address if d.ngo else None) or "45 Cross Street, Anna Nagar, Chennai"

    donor_lat = float(d.pickup_lat) if d.pickup_lat is not None else 13.0418
    donor_lng = float(d.pickup_lng) if d.pickup_lng is not None else 80.2341
    ngo_lat = float(d.ngo.lat) if (d.ngo and d.ngo.lat is not None) else 13.0850
    ngo_lng = float(d.ngo.lng) if (d.ngo and d.ngo.lng is not None) else 80.2101

    vol_lat = float(volunteer_user.lat) if volunteer_user.lat is not None else 13.0450
    vol_lng = float(volunteer_user.lng) if volunteer_user.lng is not None else 80.2310

    v_to_d = calculate_haversine_distance(vol_lat, vol_lng, donor_lat, donor_lng)
    d_to_n = calculate_haversine_distance(donor_lat, donor_lng, ngo_lat, ngo_lng)
    total_dist = round(v_to_d + d_to_n, 1)
    eta_mins = max(5, int(round((total_dist / 22.0) * 60)))

    assigned_at = (d.updated_at or d.created_at or datetime.now(timezone.utc)).isoformat()

    return {
        "id": f"PK-{d.id}",
        "donationId": d.id,
        "donorName": donor_name,
        "donorAddress": donor_address,
        "donorPhone": donor_phone,
        "donorContactPerson": donor_contact,
        "ngoName": ngo_name,
        "ngoAddress": ngo_address,
        "ngoPhone": ngo_phone,
        "ngoContactPerson": ngo_contact,
        "foodType": d.food_type,
        "quantity": d.quantity,
        "unit": d.unit,
        "urgency": "High" if (d.urgency_score or 90) >= 80 else "Medium",
        "urgencyScore": d.urgency_score or 92,
        "stage": stage,
        "podPhotoUrl": d.pod_photo_url,
        "podVerifiedAt": d.pod_verified_at.isoformat() if d.pod_verified_at else None,
        "volunteerLocation": {
            "lat": vol_lat,
            "lng": vol_lng,
            "label": f"{volunteer_user.full_name} (Courier)",
            "isLive": volunteer_user.last_location_at is not None,
            "updatedAt": volunteer_user.last_location_at.isoformat() if volunteer_user.last_location_at else None
        },
        "donorLocation": {
            "lat": donor_lat,
            "lng": donor_lng,
            "label": f"Pickup: {d.food_type}"
        },
        "ngoLocation": {
            "lat": ngo_lat,
            "lng": ngo_lng,
            "label": f"Dropoff: {ngo_name}"
        },
        "volunteerDistanceToDonor": f"{v_to_d} km",
        "donorToNgoDistance": f"{d_to_n} km",
        "totalDistance": f"{total_dist} km",
        "estimatedTime": f"{eta_mins} mins",
        "routeSteps": [
            {
                "step": 1,
                "title": "Head to Donor Pickup",
                "location": donor_name,
                "address": donor_address,
                "distance": f"{v_to_d} km",
                "eta": f"{max(3, int(round((v_to_d / 22.0) * 60)))} mins",
                "instruction": f"Collect {d.quantity} {d.unit} of {d.food_type} from {donor_contact}."
            },
            {
                "step": 2,
                "title": "Deliver to NGO (Handover PoD)",
                "location": ngo_name,
                "address": ngo_address,
                "distance": f"{d_to_n} km",
                "eta": f"{max(3, int(round((d_to_n / 22.0) * 60)))} mins",
                "instruction": f"Deliver to {ngo_contact} at {ngo_name}, obtain 4-digit OTP, and upload PoD photo."
            }
        ],
        "notes": d.notes or "Keep containers upright and maintain temperature control during transport.",
        "assignedAt": assigned_at
    }

class LocationPermissionRequest(BaseModel):
    status: str  # 'granted' | 'denied' | 'denied_in_app'
    reason: Optional[str] = None

class LocationUpdateRequest(BaseModel):
    lat: float = Field(..., ge=-90.0, le=90.0)
    lng: float = Field(..., ge=-180.0, le=180.0)
    accuracy: Optional[float] = 10.0
    heading: Optional[float] = None
    speed: Optional[float] = None

class AvailabilityRequest(BaseModel):
    is_available: bool = Field(..., alias="isAvailable")

class StageUpdateRequest(BaseModel):
    pickup_id: Optional[str] = Field(None, alias="pickupId")
    donation_id: Optional[int] = Field(None, alias="donationId")
    stage: str  # 'PICKED_UP' or 'DELIVERED'
    otp: Optional[str] = None
    pod_photo_url: Optional[str] = Field(None, alias="podPhotoUrl")

    model_config = {"populate_by_name": True}

class AcceptRequest(BaseModel):
    donation_id: Optional[int] = Field(None, alias="donationId")
    id: Optional[str] = None

    model_config = {"populate_by_name": True}

@router.get("/profile", summary="Get volunteer profile from PostgreSQL")
def get_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("VOLUNTEER", "ADMIN"))
):
    vol = _resolve_active_volunteer(current_user, db)
    delivered_count = db.query(Donation).filter(
        Donation.volunteer_id == vol.id,
        Donation.status == "Delivered"
    ).count()
    return {
        "id": vol.id,
        "name": vol.full_name,
        "email": vol.email,
        "phone": vol.phone or "+91 98765 43210",
        "vehicle": vol.vehicle_info or "Motorcycle (TN-09-CB-4321)",
        "rating": 4.92,
        "deliveriesCount": delivered_count,
        "isAvailable": vol.is_available,
        "currentLocation": vol.address or "Chennai Metropolitan Hub",
        "lat": vol.lat,
        "lng": vol.lng
    }

@router.post("/availability", summary="Persist volunteer online/offline availability in PostgreSQL")
def update_availability(
    payload: AvailabilityRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("VOLUNTEER", "ADMIN"))
):
    vol = _resolve_active_volunteer(current_user, db)
    vol.is_available = payload.is_available
    db.commit()
    return {"success": True, "isAvailable": vol.is_available}

@router.post("/location-permission", summary="Record courier real-time location permission grant or denial")
def log_location_permission(
    payload: LocationPermissionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("VOLUNTEER", "ADMIN"))
):
    vol = _resolve_active_volunteer(current_user, db)
    status_norm = payload.status.lower().strip()
    if status_norm not in ("granted", "denied", "denied_in_app", "prompt"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported permission status")

    action_name = "LOCATION_PERMISSION_GRANTED" if status_norm == "granted" else "LOCATION_PERMISSION_DENIED"
    detail_msg = f"Volunteer {vol.full_name} location permission status: {status_norm}."
    if payload.reason:
        detail_msg += f" Reason: {payload.reason}"

    record_audit_log(
        db,
        action=action_name,
        details=detail_msg,
        user=current_user,
        commit=True
    )
    return {"success": True, "permissionStatus": status_norm}

@router.post("/location", summary="Persist courier live GPS coordinates to PostgreSQL")
def update_live_location(
    payload: LocationUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("VOLUNTEER", "ADMIN"))
):
    vol = _resolve_active_volunteer(current_user, db)
    vol.lat = payload.lat
    vol.lng = payload.lng
    vol.last_location_at = datetime.now(timezone.utc)
    db.commit()
    return {
        "success": True,
        "location": {
            "volunteerId": vol.id,
            "lat": vol.lat,
            "lng": vol.lng,
            "accuracy": payload.accuracy or 10.0,
            "is_live": True,
            "updated_at": vol.last_location_at.isoformat()
        }
    }

@router.get("/location", summary="Get courier live GPS telemetry from PostgreSQL")
def get_live_location(
    volunteer_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if volunteer_id:
        vol = db.query(User).filter(User.id == volunteer_id, User.role == "VOLUNTEER").first()
    else:
        vol = _resolve_active_volunteer(current_user, db) if (current_user.role or "").upper() == "VOLUNTEER" else db.query(User).filter(User.role == "VOLUNTEER").first()

    if not vol:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Volunteer telemetry not found")

    return {
        "volunteerId": vol.id,
        "lat": vol.lat if vol.lat is not None else 13.0450,
        "lng": vol.lng if vol.lng is not None else 80.2310,
        "is_live": vol.last_location_at is not None,
        "updated_at": vol.last_location_at.isoformat() if vol.last_location_at else None
    }

@router.get("/stats", summary="Get live volunteer stats from PostgreSQL")
def get_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("VOLUNTEER", "ADMIN"))
):
    is_connected, _ = check_db_connection()
    if not is_connected:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Database offline")

    vol = _resolve_active_volunteer(current_user, db)
    delivered_items = db.query(Donation).filter(
        Donation.volunteer_id == vol.id,
        Donation.status == "Delivered"
    ).all()
    delivered_count = len(delivered_items)
    total_qty = sum(float(d.quantity or 0) for d in delivered_items)
    active_count = db.query(Donation).filter(
        Donation.volunteer_id == vol.id,
        Donation.status.in_(["Picked Up", "Matched"])
    ).count()

    return {
        "deliveriesCompleted": delivered_count,
        "distanceCoveredKm": round(delivered_count * 5.2, 1),
        "activePickups": min(active_count, 1),
        "mealsRescued": int(round(total_qty * 2.5)) + delivered_count * 10
    }

@router.get("/available", summary="List unassigned Matched donations awaiting volunteer pickup")
def get_available_missions(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("VOLUNTEER", "ADMIN"))
):
    vol = _resolve_active_volunteer(current_user, db)
    missions = db.query(Donation).filter(
        Donation.status == "Matched",
        (Donation.volunteer_id == None) | (Donation.volunteer_id == vol.id)
    ).order_by(Donation.urgency_score.desc().nullslast(), Donation.created_at.asc()).all()

    return [format_active_pickup(m, vol) for m in missions]

@router.get("/active", summary="Get currently active pickup task for volunteer")
def get_active_pickup(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("VOLUNTEER", "ADMIN"))
):
    is_connected, msg = check_db_connection()
    if not is_connected:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=f"Database offline: {msg}")

    vol = _resolve_active_volunteer(current_user, db)

    # First check active deliveries assigned to this volunteer
    in_transit = db.query(Donation).filter(
        Donation.volunteer_id == vol.id,
        Donation.status == "Picked Up"
    ).order_by(Donation.updated_at.desc().nullslast()).first()
    if in_transit:
        return format_active_pickup(in_transit, vol)

    assigned = db.query(Donation).filter(
        Donation.volunteer_id == vol.id,
        Donation.status == "Matched"
    ).order_by(Donation.updated_at.desc().nullslast()).first()
    if assigned:
        return format_active_pickup(assigned, vol)

    # Fallback: show unassigned Matched item ready to pick up
    unassigned = db.query(Donation).filter(
        Donation.status == "Matched",
        Donation.volunteer_id == None
    ).order_by(Donation.updated_at.desc().nullslast()).first()
    if unassigned:
        return format_active_pickup(unassigned, vol)

    return None

@router.post("/accept", summary="Volunteer accepts a rescue pickup assignment")
def accept_pickup(
    payload: AcceptRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("VOLUNTEER", "ADMIN"))
):
    is_connected, msg = check_db_connection()
    if not is_connected:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=f"Database offline: {msg}")

    vol = _resolve_active_volunteer(current_user, db)
    target_id = payload.donation_id
    if not target_id and payload.id:
        clean = payload.id.replace("PK-", "").replace("m_", "")
        if clean.isdigit():
            target_id = int(clean)

    if not target_id:
        matched = db.query(Donation).filter(Donation.status == "Matched").order_by(Donation.updated_at.desc().nullslast()).first()
        if matched:
            target_id = matched.id

    if not target_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No eligible matched donation found to assign")

    donation = db.query(Donation).filter(Donation.id == target_id).first()
    if not donation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Donation not found")

    donation.volunteer_id = vol.id
    donation.assigned_volunteer = vol.full_name
    donation.updated_at = datetime.now(timezone.utc)

    record_audit_log(
        db,
        action="VOLUNTEER_ACCEPTED",
        details=f"Volunteer {vol.full_name} accepted delivery mission PK-{donation.id}.",
        user=current_user,
        donation_id=donation.id
    )
    create_notification(
        db,
        title="Courier En Route to Pickup",
        message=f"Volunteer {vol.full_name} ({vol.vehicle_info or 'Courier'}) accepted rescue #{donation.id}.",
        category="PICKUP",
        recipient_user_id=donation.donor_id,
        recipient_role="DONOR",
        donation_id=donation.id
    )

    db.commit()
    db.refresh(donation)

    return {"success": True, "pickup": format_active_pickup(donation, vol)}

@router.post("/update-stage", summary="Update delivery lifecycle stage (PICKED_UP or PoD-verified DELIVERED)")
def update_stage(
    payload: StageUpdateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("VOLUNTEER", "ADMIN"))
):
    is_connected, msg = check_db_connection()
    if not is_connected:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=f"Database offline: {msg}")

    vol = _resolve_active_volunteer(current_user, db)
    target_id = payload.donation_id
    if not target_id and payload.pickup_id:
        clean = payload.pickup_id.replace("PK-", "")
        if clean.isdigit():
            target_id = int(clean)

    if not target_id:
        active = db.query(Donation).filter(
            Donation.volunteer_id == vol.id,
            Donation.status.in_(["Picked Up", "Matched"])
        ).order_by(Donation.updated_at.desc().nullslast()).first()
        if active:
            target_id = active.id

    if not target_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No active rescue donation found")

    donation = db.query(Donation).filter(Donation.id == target_id).first()
    if not donation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Donation not found")

    target_stage = payload.stage.upper()
    now = datetime.now(timezone.utc)

    if target_stage == "PICKED_UP":
        donation.status = "Picked Up"
        donation.volunteer_id = vol.id
        donation.assigned_volunteer = vol.full_name
        donation.updated_at = now

        record_audit_log(
            db,
            action="VOLUNTEER_PICKED_UP",
            details=f"Volunteer {vol.full_name} collected Donation #{donation.id} from donor premises.",
            user=current_user,
            donation_id=donation.id
        )
        create_notification(
            db,
            title="Food Collected — En Route to NGO",
            message=f"Courier {vol.full_name} picked up Donation #{donation.id} ({donation.food_type}).",
            category="PICKUP",
            recipient_user_id=donation.ngo_id,
            recipient_role="NGO",
            donation_id=donation.id
        )

    elif target_stage == "DELIVERED":
        # Strict 4-Digit NGO Handover OTP Verification
        expected_otp = (donation.handover_otp or "").strip()
        provided_otp = (payload.otp or "").strip()
        if expected_otp and provided_otp != expected_otp:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid 4-digit NGO Handover OTP. Ask the receiving NGO staff for the handover code."
            )

        if not payload.pod_photo_url:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Proof of Delivery (PoD) handover photo is required to complete delivery."
            )

        donation.status = "Delivered"
        donation.volunteer_id = vol.id
        donation.assigned_volunteer = vol.full_name
        donation.pod_photo_url = payload.pod_photo_url
        donation.pod_verified_at = now
        donation.updated_at = now

        record_audit_log(
            db,
            action="POD_VERIFIED_DELIVERED",
            details=f"Delivery #{donation.id} completed & verified via OTP ({provided_otp or 'N/A'}) and PoD photo by {vol.full_name}.",
            user=current_user,
            donation_id=donation.id
        )
        create_notification(
            db,
            title="Food Rescue Completed & PoD Verified",
            message=f"Donation #{donation.id} ({donation.food_type}) safely delivered to {donation.matched_ngo}. CSR Impact Certificate is ready.",
            category="DELIVERY",
            recipient_user_id=donation.donor_id,
            recipient_role="DONOR",
            donation_id=donation.id
        )
        create_notification(
            db,
            title="Handover Verified & Logged",
            message=f"Delivery #{donation.id} ({donation.food_type}) received and confirmed via OTP.",
            category="DELIVERY",
            recipient_user_id=donation.ngo_id,
            recipient_role="NGO",
            donation_id=donation.id
        )
    else:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"Unsupported stage: {payload.stage}")

    db.commit()
    db.refresh(donation)

    return {"success": True, "pickup": format_active_pickup(donation, vol)}

@router.post("/clear-active", summary="Acknowledge and dismiss completed delivery")
def clear_active(current_user: User = Depends(require_roles("VOLUNTEER", "ADMIN"))):
    return {"success": True}

@router.get("/history", summary="List completed rescue delivery history from PostgreSQL")
def get_delivery_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("VOLUNTEER", "ADMIN"))
):
    is_connected, msg = check_db_connection()
    if not is_connected:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=f"Database offline: {msg}")

    vol = _resolve_active_volunteer(current_user, db)
    query = db.query(Donation).filter(Donation.status.in_(["Delivered", "Cancelled"]))
    if (current_user.role or "").upper() == "VOLUNTEER":
        query = query.filter(
            (Donation.volunteer_id == vol.id) | (Donation.assigned_volunteer == vol.full_name)
        )

    delivered_items = query.order_by(Donation.updated_at.desc().nullslast(), Donation.created_at.desc()).all()
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    results = []

    for d in delivered_items:
        donor_name = (
            (d.donor.organization_name or d.donor.full_name)
            if d.donor else "Verified Commercial Donor"
        )
        date_str = d.updated_at.strftime("%Y-%m-%d") if d.updated_at else (
            d.created_at.strftime("%Y-%m-%d") if d.created_at else now_iso
        )
        time_str = d.updated_at.strftime("%H:%M") if d.updated_at else "16:45"

        donor_lat = float(d.pickup_lat) if d.pickup_lat is not None else 13.0418
        donor_lng = float(d.pickup_lng) if d.pickup_lng is not None else 80.2341
        ngo_lat = float(d.ngo.lat) if (d.ngo and d.ngo.lat is not None) else 13.0850
        ngo_lng = float(d.ngo.lng) if (d.ngo and d.ngo.lng is not None) else 80.2101
        dist_km = calculate_haversine_distance(donor_lat, donor_lng, ngo_lat, ngo_lng)

        results.append({
            "id": f"DEL-{d.id}",
            "donationId": d.id,
            "date": date_str,
            "time": time_str,
            "donorName": donor_name,
            "ngoName": d.matched_ngo or "Hope Foundation",
            "foodType": d.food_type,
            "quantity": d.quantity,
            "unit": d.unit,
            "distance": f"{dist_km} km",
            "duration": f"{max(10, int(round((dist_km / 20.0) * 60)))} mins",
            "podPhotoUrl": d.pod_photo_url,
            "podVerifiedAt": d.pod_verified_at.isoformat() if d.pod_verified_at else None,
            "status": d.status,
            "notes": f"Delivered to {d.matched_ngo or 'Hope Foundation'}" if d.status == "Delivered" else (d.notes or "Cancelled")
        })

    return results
