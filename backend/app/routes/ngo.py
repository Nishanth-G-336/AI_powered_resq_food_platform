import math
import random
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from ..database import get_db, check_db_connection
from ..models.donation import Donation
from ..models.user import User
from .auth import require_roles
from ..utils.audit import record_audit_log
from ..utils.notifications import create_notification

router = APIRouter(prefix="/ngo", tags=["NGO Operations"])

def calculate_haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in km via the Haversine formula."""
    R = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return round(R * c, 2)

def _resolve_active_ngo(current_user: User, db: Session) -> User:
    """Returns the authenticated NGO user, or default NGO when an Admin inspects the portal."""
    if (current_user.role or "").upper() == "NGO":
        return current_user
    ngo_user = db.query(User).filter(User.role == "NGO", User.is_active == True).order_by(User.id.asc()).first()
    if not ngo_user:
        return current_user
    return ngo_user

@router.get("/profile", summary="Get current authenticated NGO profile from PostgreSQL")
def get_ngo_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("NGO", "ADMIN"))
):
    ngo = _resolve_active_ngo(current_user, db)
    return {
        "id": ngo.id,
        "name": ngo.organization_name or ngo.full_name,
        "contactPerson": ngo.full_name,
        "email": ngo.email,
        "address": ngo.address or "45 Cross Street, Anna Nagar, Chennai",
        "phone": ngo.phone or "+91 98765 99887",
        "lat": ngo.lat if ngo.lat is not None else 13.0850,
        "lng": ngo.lng if ngo.lng is not None else 80.2101,
        "capacity_kg": ngo.capacity_kg or 500.0
    }

@router.get("/matches", summary="List food donations available for NGO claiming with dynamic radius expansion")
def list_available_matches(
    radius_km: Optional[float] = Query(
        None,
        description="Search radius override in km (defaults to multi-tier dynamic expansion: 5 -> 15 -> 25 km)"
    ),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("NGO", "ADMIN"))
):
    is_connected, msg = check_db_connection()
    if not is_connected:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database is offline: {msg}"
        )

    active_ngo = _resolve_active_ngo(current_user, db)
    ngo_lat = float(active_ngo.lat) if active_ngo.lat is not None else 13.0850
    ngo_lng = float(active_ngo.lng) if active_ngo.lng is not None else 80.2101
    ngo_name = active_ngo.organization_name or active_ngo.full_name

    unclaimed = db.query(Donation).filter(
        Donation.status.in_(["Posted", "Matched"])
    ).order_by(Donation.created_at.desc()).all()

    now = datetime.now(timezone.utc)
    results = []

    for d in unclaimed:
        # Skip items this NGO previously declined unless no other option
        declined_list = set(filter(None, (d.declined_ngo_ids or "").split(",")))
        if d.status == "Posted" and (str(active_ngo.id) in declined_list or ngo_name in declined_list):
            continue

        # If already Matched to a DIFFERENT NGO, do not show in another NGO's unclaimed queue
        if d.status == "Matched" and d.ngo_id and d.ngo_id != active_ngo.id and (current_user.role or "").upper() != "ADMIN":
            continue

        donor_lat = float(d.pickup_lat) if d.pickup_lat is not None else 13.0418
        donor_lng = float(d.pickup_lng) if d.pickup_lng is not None else 80.2341
        donor_display = (
            (d.donor.organization_name or d.donor.full_name)
            if d.donor else "Verified Commercial Donor"
        )

        distance_km = calculate_haversine_distance(ngo_lat, ngo_lng, donor_lat, donor_lng)

        age_minutes = 0.0
        if d.created_at:
            created_utc = d.created_at.replace(tzinfo=timezone.utc) if d.created_at.tzinfo is None else d.created_at
            age_minutes = max(0.0, (now - created_utc).total_seconds() / 60.0)

        urgency_val = d.urgency_score or 75
        stored_radius = float(d.search_radius_km or 5.0)

        if radius_km is not None:
            effective_radius = radius_km
            expansion_tier = f"Custom Override ({radius_km} km)"
        elif stored_radius >= 25.0 or age_minutes >= 30.0 or urgency_val >= 85:
            effective_radius = 25.0
            expansion_tier = "Tier 3: Regional Emergency (25 km)"
        elif stored_radius >= 15.0 or age_minutes >= 15.0:
            effective_radius = 15.0
            expansion_tier = "Tier 2: Expanded (+10 km -> 15 km)"
        else:
            effective_radius = 5.0
            expansion_tier = "Tier 1: Immediate Local (5 km)"

        within_radius = distance_km <= effective_radius
        if radius_km is not None and not within_radius:
            continue

        # Reveal handover OTP only if matched to this NGO (or Admin)
        otp_visible = d.handover_otp if (d.status == "Matched" and (d.ngo_id == active_ngo.id or current_user.role == "ADMIN")) else None

        results.append({
            "id": f"m_{d.id}",
            "donationId": str(d.id),
            "donorName": donor_display,
            "foodType": d.food_type,
            "quantity": d.quantity,
            "unit": d.unit,
            "pickupLocation": d.pickup_location or "124 Market Road, T. Nagar, Chennai",
            "pickupLat": donor_lat,
            "pickupLng": donor_lng,
            "distance": f"{distance_km} km",
            "distanceKm": distance_km,
            "searchRadiusKm": effective_radius,
            "expansionTier": expansion_tier,
            "withinRadius": within_radius,
            "urgency": "High" if urgency_val >= 80 else "Medium",
            "urgencyScore": urgency_val,
            "aiFreshness": d.freshness_estimate or "High",
            "expiryTime": d.expiry_time.isoformat() if d.expiry_time else None,
            "imageUrl": d.image_url or "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?auto=format&fit=crop&q=80&w=400&h=300",
            "matchedNgo": d.matched_ngo,
            "handoverOtp": otp_visible,
            "rerouteCount": d.reroute_count or 0,
            "status": d.status
        })

    return results

@router.post("/matches/{donation_id}/accept", summary="NGO accepts a matched donation and generates 4-digit Handover OTP")
def accept_match(
    donation_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("NGO", "ADMIN"))
):
    is_connected, msg = check_db_connection()
    if not is_connected:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database is offline: {msg}"
        )

    numeric_id_str = donation_id.replace("m_", "")
    try:
        target_id = int(numeric_id_str)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid donation ID format")

    donation = db.query(Donation).filter(Donation.id == target_id).first()
    if not donation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Donation not found")

    if donation.status == "Cancelled":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot accept: donation has already been cancelled by the donor."
        )

    if donation.status == "Delivered":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Donation is already delivered.")

    active_ngo = _resolve_active_ngo(current_user, db)
    ngo_name = active_ngo.organization_name or active_ngo.full_name

    # Generate 4-digit NGO Handover OTP for secure courier Proof of Delivery (PoD)
    handover_otp = donation.handover_otp or f"{random.randint(1000, 9999)}"

    donation.status = "Matched"
    donation.ngo_id = active_ngo.id
    donation.matched_ngo = ngo_name
    donation.handover_otp = handover_otp
    donation.updated_at = datetime.now(timezone.utc)

    record_audit_log(
        db,
        action="NGO_ACCEPTED",
        details=f"{ngo_name} claimed Donation #{donation.id} ({donation.food_type}); Handover OTP issued.",
        user=current_user,
        donation_id=donation.id
    )
    create_notification(
        db,
        title="Donation Claimed by NGO",
        message=f"{ngo_name} accepted your donation #{donation.id} ({donation.food_type}). Dispatching nearest courier.",
        category="MATCH",
        recipient_user_id=donation.donor_id,
        recipient_role="DONOR",
        donation_id=donation.id
    )
    create_notification(
        db,
        title="New Rescue Pickup Ready for Dispatch",
        message=f"Pickup #{donation.id} ({donation.food_type}) needs delivery from {donation.pickup_location} to {ngo_name}.",
        category="PICKUP",
        recipient_role="VOLUNTEER",
        donation_id=donation.id
    )

    db.commit()
    db.refresh(donation)

    return {
        "success": True,
        "message": f"Donation {target_id} successfully claimed by {ngo_name}. Share Handover OTP {handover_otp} with courier upon delivery.",
        "handoverOtp": handover_otp,
        "donation": {
            "id": donation.id,
            "foodType": donation.food_type,
            "status": donation.status,
            "matchedNgo": donation.matched_ngo,
            "handoverOtp": handover_otp
        }
    }

@router.post("/matches/{donation_id}/reject", summary="NGO declines match — automatically reroutes to next nearest PostgreSQL NGO")
def reject_match(
    donation_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("NGO", "ADMIN"))
):
    is_connected, msg = check_db_connection()
    if not is_connected:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database is offline: {msg}"
        )

    numeric_id_str = donation_id.replace("m_", "")
    try:
        target_id = int(numeric_id_str)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid donation ID format")

    donation = db.query(Donation).filter(Donation.id == target_id).first()
    if not donation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Donation not found")

    active_ngo = _resolve_active_ngo(current_user, db)
    declining_name = active_ngo.organization_name or active_ngo.full_name

    declined_set = set(filter(None, (donation.declined_ngo_ids or "").split(",")))
    declined_set.add(str(active_ngo.id))
    declined_set.add(declining_name)

    donor_lat = float(donation.pickup_lat) if donation.pickup_lat is not None else 13.0418
    donor_lng = float(donation.pickup_lng) if donation.pickup_lng is not None else 80.2341

    all_ngos = db.query(User).filter(User.role == "NGO", User.is_active == True).all()
    candidates = [
        n for n in all_ngos
        if str(n.id) not in declined_set and (n.organization_name or n.full_name) not in declined_set
    ]
    if not candidates:
        candidates = [n for n in all_ngos if n.id != active_ngo.id] or all_ngos

    candidates.sort(
        key=lambda n: calculate_haversine_distance(donor_lat, donor_lng, n.lat or 13.0850, n.lng or 80.2101)
    )
    next_ngo = candidates[0]
    next_name = next_ngo.organization_name or next_ngo.full_name
    new_distance_km = calculate_haversine_distance(
        next_ngo.lat or 13.0850, next_ngo.lng or 80.2101, donor_lat, donor_lng
    )

    donation.status = "Posted"
    donation.ngo_id = next_ngo.id
    donation.matched_ngo = next_name
    donation.declined_ngo_ids = ",".join(sorted(declined_set))
    donation.reroute_count = (donation.reroute_count or 0) + 1
    donation.search_radius_km = max(float(donation.search_radius_km or 5.0), 15.0)
    donation.notes = f"{donation.notes or ''} [Auto-rerouted from {declining_name} to {next_name} ({new_distance_km} km)]".strip()
    donation.updated_at = datetime.now(timezone.utc)

    record_audit_log(
        db,
        action="NGO_REJECTED_REROUTED",
        details=f"{declining_name} declined Donation #{donation.id}; rerouted to {next_name} ({new_distance_km} km).",
        user=current_user,
        donation_id=donation.id
    )
    create_notification(
        db,
        title="Rerouted Food Surplus Assigned",
        message=f"Urgent match #{donation.id} ({donation.food_type}) was rerouted to {next_name} ({new_distance_km} km).",
        category="MATCH",
        recipient_user_id=next_ngo.id,
        recipient_role="NGO",
        donation_id=donation.id
    )

    db.commit()
    db.refresh(donation)

    return {
        "success": True,
        "message": f"Match declined by {declining_name}. Automated failover triggered: rerouted to next nearest NGO: {next_name} ({new_distance_km} km away).",
        "donationId": target_id,
        "previousNgo": declining_name,
        "reroutedToNgo": next_name,
        "reroutedNgoAddress": next_ngo.address or "Verified NGO Shelter",
        "distanceToReroutedNgo": f"{new_distance_km} km",
        "newStatus": donation.status,
        "searchRadiusExpandedByKm": 10.0
    }

@router.get("/history", summary="Get NGO donation acceptance & PoD history from PostgreSQL")
def get_ngo_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("NGO", "ADMIN"))
):
    is_connected, msg = check_db_connection()
    if not is_connected:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database is offline: {msg}"
        )

    active_ngo = _resolve_active_ngo(current_user, db)
    query = db.query(Donation).filter(Donation.status.in_(["Matched", "Picked Up", "Delivered"]))
    if (current_user.role or "").upper() == "NGO":
        query = query.filter(Donation.ngo_id == active_ngo.id)

    history_items = query.order_by(Donation.updated_at.desc().nullslast(), Donation.created_at.desc()).all()
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    results = []
    for d in history_items:
        donor_display = (
            (d.donor.organization_name or d.donor.full_name)
            if d.donor else "Verified Commercial Donor"
        )
        results.append({
            "id": f"h_{d.id}",
            "donationId": str(d.id),
            "date": d.created_at.strftime("%Y-%m-%d") if d.created_at else now_iso,
            "donorName": donor_display,
            "foodType": d.food_type,
            "quantity": d.quantity,
            "unit": d.unit,
            "handoverOtp": d.handover_otp,
            "podPhotoUrl": d.pod_photo_url,
            "podVerifiedAt": d.pod_verified_at.isoformat() if d.pod_verified_at else None,
            "matchedNgo": d.matched_ngo,
            "status": d.status
        })

    return results
