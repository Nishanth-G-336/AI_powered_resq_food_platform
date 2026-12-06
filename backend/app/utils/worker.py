import asyncio
import logging
import math
from datetime import datetime, timezone
from typing import Dict, Any, List
from sqlalchemy.orm import Session

from ..database import SessionLocal, check_db_connection
from ..models.donation import Donation
from ..models.user import User
from .audit import record_audit_log
from .notifications import create_notification

logger = logging.getLogger("resq_backend.worker")

def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return round(r * c, 2)

def run_escalation_and_expiry_sweep(db: Session) -> Dict[str, Any]:
    """
    Periodic Automated Background Sweeper:
    1. Marks expired Posted/Matched donations past expiry_time as 'Expired'.
    2. Expands search_radius_km automatically:
       - >= 15 mins unclaimed -> 15.0 km (Tier 2)
       - >= 30 mins unclaimed or urgency >= 85 -> 25.0 km (Tier 3)
    3. Auto-reroutes Matched donations idle for >= 20 mins without pickup to the next nearest active NGO.
    """
    now = datetime.now(timezone.utc)
    summary = {
        "expired_count": 0,
        "radius_expanded_count": 0,
        "auto_rerouted_count": 0,
        "checked_at": now.isoformat()
    }

    active_items = db.query(Donation).filter(
        Donation.status.in_(["Posted", "Matched"])
    ).all()

    active_ngos: List[User] = db.query(User).filter(
        User.role == "NGO",
        User.is_active == True
    ).all()

    dirty = False

    for d in active_items:
        # 1. Check Expiry
        if d.expiry_time:
            exp_utc = d.expiry_time.replace(tzinfo=timezone.utc) if d.expiry_time.tzinfo is None else d.expiry_time
            if exp_utc < now:
                old_status = d.status
                d.status = "Expired"
                d.notes = f"{d.notes or ''} [AUTO-EXPIRED at {now.strftime('%Y-%m-%d %H:%M UTC')}]".strip()
                d.updated_at = now
                record_audit_log(
                    db,
                    action="AUTO_EXPIRED",
                    details=f"Donation #{d.id} ({d.food_type}) transitioned from {old_status} to Expired past expiry_time.",
                    donation_id=d.id
                )
                create_notification(
                    db,
                    title="Donation Window Expired",
                    message=f"Donation #{d.id} ({d.food_type}) passed its safe consumption limit and was closed.",
                    category="ALERT",
                    recipient_user_id=d.donor_id,
                    recipient_role="DONOR",
                    donation_id=d.id
                )
                summary["expired_count"] += 1
                dirty = True
                continue

        # Compute elapsed age
        created_utc = d.created_at.replace(tzinfo=timezone.utc) if (d.created_at and d.created_at.tzinfo is None) else (d.created_at or now)
        age_minutes = max(0.0, (now - created_utc).total_seconds() / 60.0)
        urgency_val = d.urgency_score or 75

        # 2. Automatic Dynamic Radius Expansion (5km -> 15km at 15m -> 25km at 30m)
        target_radius = 5.0
        if age_minutes >= 30.0 or urgency_val >= 85:
            target_radius = 25.0
        elif age_minutes >= 15.0:
            target_radius = 15.0

        current_radius = float(d.search_radius_km or 5.0)
        if target_radius > current_radius:
            d.search_radius_km = target_radius
            d.updated_at = now
            record_audit_log(
                db,
                action="AUTO_RADIUS_EXPANDED",
                details=f"Donation #{d.id} radius expanded from {current_radius} km to {target_radius} km (age={age_minutes:.1f}m, urgency={urgency_val}).",
                donation_id=d.id
            )
            create_notification(
                db,
                title=f"Rescue Radius Expanded to {int(target_radius)} km",
                message=f"Urgent food surplus #{d.id} ({d.food_type}) is now open to NGOs within {int(target_radius)} km.",
                category="ALERT",
                recipient_role="NGO",
                donation_id=d.id
            )
            summary["radius_expanded_count"] += 1
            dirty = True

        # 3. 20-Minute Inactivity Auto-Reroute for Matched donations without courier pickup
        if d.status == "Matched" and not d.assigned_volunteer:
            ref_time = d.updated_at or d.created_at or now
            ref_utc = ref_time.replace(tzinfo=timezone.utc) if ref_time.tzinfo is None else ref_time
            idle_minutes = max(0.0, (now - ref_utc).total_seconds() / 60.0)

            if idle_minutes >= 20.0 and len(active_ngos) > 1:
                declined_set = set(filter(None, (d.declined_ngo_ids or "").split(",")))
                if d.ngo_id:
                    declined_set.add(str(d.ngo_id))
                elif d.matched_ngo:
                    declined_set.add(d.matched_ngo)

                donor_lat = float(d.pickup_lat) if d.pickup_lat is not None else 13.0418
                donor_lng = float(d.pickup_lng) if d.pickup_lng is not None else 80.2341

                candidates = [
                    n for n in active_ngos
                    if str(n.id) not in declined_set and (n.organization_name or n.full_name) not in declined_set
                ]
                if not candidates:
                    # Reset cycle if all NGOs tried
                    candidates = [n for n in active_ngos if n.id != d.ngo_id]

                if candidates:
                    candidates.sort(key=lambda n: haversine_km(donor_lat, donor_lng, n.lat or 13.0850, n.lng or 80.2101))
                    next_ngo = candidates[0]
                    next_name = next_ngo.organization_name or next_ngo.full_name
                    prev_name = d.matched_ngo or "Previous NGO"

                    d.declined_ngo_ids = ",".join(sorted(declined_set))
                    d.ngo_id = next_ngo.id
                    d.matched_ngo = next_name
                    d.reroute_count = (d.reroute_count or 0) + 1
                    d.search_radius_km = max(float(d.search_radius_km or 5.0), 15.0)
                    d.status = "Posted"
                    d.notes = f"{d.notes or ''} [20m Inactivity Auto-Reroute: {prev_name} -> {next_name}]".strip()
                    d.updated_at = now

                    record_audit_log(
                        db,
                        action="AUTO_REROUTED_INACTIVITY",
                        details=f"Donation #{d.id} idle for {idle_minutes:.1f}m; auto-rerouted from {prev_name} to {next_name}.",
                        donation_id=d.id
                    )
                    create_notification(
                        db,
                        title="Priority Auto-Rerouted Match",
                        message=f"Donation #{d.id} ({d.food_type}) was reassigned to {next_name} after 20-min inactivity.",
                        category="MATCH",
                        recipient_user_id=next_ngo.id,
                        recipient_role="NGO",
                        donation_id=d.id
                    )
                    summary["auto_rerouted_count"] += 1
                    dirty = True

    if dirty:
        db.commit()

    return summary

async def background_inactivity_worker(interval_seconds: int = 60):
    """Async background daemon loop invoked via FastAPI lifespan."""
    logger.info(f"Background escalation & expiry worker started (interval={interval_seconds}s)")
    while True:
        try:
            is_ok, _ = check_db_connection()
            if is_ok:
                db = SessionLocal()
                try:
                    res = run_escalation_and_expiry_sweep(db)
                    if res["expired_count"] or res["radius_expanded_count"] or res["auto_rerouted_count"]:
                        logger.info(f"Background sweep executed: {res}")
                finally:
                    db.close()
        except asyncio.CancelledError:
            logger.info("Background worker received shutdown signal.")
            break
        except Exception as exc:
            logger.warning(f"Background worker iteration error: {exc}")
        await asyncio.sleep(interval_seconds)
