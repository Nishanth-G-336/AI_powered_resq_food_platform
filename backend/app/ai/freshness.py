"""
Freshness & Perishability Estimation Engine for ResQ Food Platform.

Implements a hybrid algorithmic decay model based on:
1. Food Perishability Matrix (Microbial growth susceptibility & moisture content)
2. Thermal Storage Environment (Ambient, Refrigerated, Hot-Insulated)
3. Elapsed Preparation / Cook Time
4. Absolute Safe Expiry Limits

IMPORTANT ACADEMIC & SAFETY BOUNDARY:
This heuristic model provides an operational logistics triage score (0-100) 
for NGO redistribution priority. It does NOT replace physical sensory inspection and 
does NOT guarantee microbial safety or edibility.
"""

from datetime import datetime, timezone
from typing import Dict, Any, Optional, List, Tuple
from enum import Enum

class StorageCondition(str, Enum):
    AMBIENT = "ambient"               # ~20°C - 28°C (Baseline rate: 1.0)
    REFRIGERATED = "refrigerated"     # <= 4°C (Slows kinetics: 0.35 rate)
    HOT_INSULATED = "hot_insulated"   # >= 60°C (Thermal safety: 0.50 rate, max 4h)

class PerishabilityTier(str, Enum):
    HIGH = "high"       # Dairy gravies, cooked meats, moist rice, paneer
    MEDIUM = "medium"   # Flatbreads, stuffed snacks, steamed foods
    LOW = "low"         # Deep fried dry snacks, dry bakery, uncut fruits

# Perishability classification map for known food categories & keywords
FOOD_PERISHABILITY_MAP: Dict[str, PerishabilityTier] = {
    # High Perishability (Base safe window: 6.0 hours ambient)
    "dal_makhani": PerishabilityTier.HIGH,
    "kadai_paneer": PerishabilityTier.HIGH,
    "biryani": PerishabilityTier.HIGH,           # High Bacillus cereus risk in cooked rice/meat
    "fried_rice": PerishabilityTier.HIGH,
    "white_rice": PerishabilityTier.HIGH,
    "chole_bhature": PerishabilityTier.HIGH,     # Gravy element is highly perishable
    "pav_bhaji": PerishabilityTier.HIGH,         # Moist buttery mashed vegetable gravy
    
    # Medium Perishability (Base safe window: 14.0 hours ambient)
    "chapati": PerishabilityTier.MEDIUM,
    "butter_naan": PerishabilityTier.MEDIUM,
    "idli": PerishabilityTier.MEDIUM,
    "masala_dosa": PerishabilityTier.MEDIUM,
    "dhokla": PerishabilityTier.MEDIUM,
    "momos": PerishabilityTier.MEDIUM,
    "burger": PerishabilityTier.MEDIUM,
    "kaathi_rolls": PerishabilityTier.MEDIUM,
    "pizza": PerishabilityTier.MEDIUM,
    
    # Low Perishability / Dry (Base safe window: 36.0 hours ambient)
    "samosa": PerishabilityTier.LOW,
    "pakode": PerishabilityTier.LOW,
}

# Baseline safe redistribution window in hours under ambient room temperature (25°C)
TIER_BASELINE_HOURS: Dict[PerishabilityTier, float] = {
    PerishabilityTier.HIGH: 6.0,
    PerishabilityTier.MEDIUM: 14.0,
    PerishabilityTier.LOW: 36.0,
}

# Storage decay modifiers: multiplier applied to decay rate
# Lower multiplier means slower decay (longer effective shelf life)
STORAGE_MODIFIERS: Dict[str, float] = {
    StorageCondition.AMBIENT.value: 1.0,
    StorageCondition.REFRIGERATED.value: 0.35,      # ~2.85x extension
    StorageCondition.HOT_INSULATED.value: 0.50,     # ~2.0x extension
}

DISCLAIMER_TEXT = (
    "Operational logistics estimate only. Visual and algorithmic calculations do NOT "
    "evaluate microbial safety, bacterial toxins, or edibility. Physical sensory inspection "
    "(appearance, odor, temperature) upon pickup by the recipient/NGO is mandatory."
)

def determine_perishability(food_type: str, category: Optional[str] = None) -> Tuple[PerishabilityTier, str]:
    """
    Identifies the perishability tier based on category identifier or keyword heuristics.
    """
    # 1. Match category ID if provided
    if category:
        normalized_cat = category.strip().lower().replace(" ", "_")
        if normalized_cat in FOOD_PERISHABILITY_MAP:
            tier = FOOD_PERISHABILITY_MAP[normalized_cat]
            return tier, f"Category match '{normalized_cat}'"

    # 2. Match food_type string keywords
    text = (food_type or "").lower()

    high_keywords = [
        "curry", "gravy", "paneer", "dal", "dhal", "makhani", "rice", "biryani",
        "pulao", "meat", "chicken", "fish", "egg", "milk", "dairy", "soup",
        "pasta", "chole", "pav bhaji", "sauce", "korma"
    ]
    if any(k in text for k in high_keywords):
        return PerishabilityTier.HIGH, "Moist cooked dish / dairy / rice base (High Perishability)"

    low_keywords = [
        "samosa", "pakode", "pakora", "dry", "biscuit", "cookie", "chips",
        "wafers", "snack", "bread loaf", "fruit", "apple", "banana", "bakery"
    ]
    if any(k in text for k in low_keywords):
        return PerishabilityTier.LOW, "Dry or deep-fried preparation (Low Perishability)"

    # Default fallback
    return PerishabilityTier.MEDIUM, "Standard cooked meal / bakery item (Medium Perishability)"

def estimate_freshness(
    food_type: str,
    category: Optional[str] = None,
    storage_condition: str = "ambient",
    cooked_at: Optional[datetime] = None,
    hours_since_cooked: Optional[float] = None,
    expiry_time: Optional[datetime] = None,
    now: Optional[datetime] = None
) -> Dict[str, Any]:
    """
    Calculates the hybrid freshness score, urgency level, safe redistribution window,
    and explanatory breakdown factors.
    """
    if now is None:
        now = datetime.now(timezone.utc)
    elif now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)

    # 1. Determine Perishability Tier & Baseline Hours
    tier, tier_reason = determine_perishability(food_type, category)
    t_base = TIER_BASELINE_HOURS[tier]

    # 2. Thermal Storage Environment Modifier
    storage_key = (storage_condition or "ambient").strip().lower()
    modifier = STORAGE_MODIFIERS.get(storage_key, 1.0)
    storage_label = {
        "ambient": "Ambient Room Temp (20°C–28°C)",
        "refrigerated": "Refrigerated / Chilled (≤ 4°C)",
        "hot_insulated": "Hot-Insulated Container (≥ 60°C)"
    }.get(storage_key, storage_key.title())

    # Effective safe window in hours: T_effective = T_base / modifier
    t_effective = round(t_base / modifier, 1)

    # 3. Elapsed Time Calculation
    if hours_since_cooked is not None and hours_since_cooked >= 0:
        t_elapsed = float(hours_since_cooked)
    elif cooked_at is not None:
        if cooked_at.tzinfo is None:
            cooked_at = cooked_at.replace(tzinfo=timezone.utc)
        diff_hours = (now - cooked_at).total_seconds() / 3600.0
        t_elapsed = max(0.0, round(diff_hours, 1))
    else:
        # Default assumption: prepared 1.0 hour prior to listing
        t_elapsed = 1.0

    # 4. Decay and Raw Freshness Calculation
    decay_ratio = min(1.0, t_elapsed / t_effective)
    # Non-linear decay curve (decay^1.15)
    freshness_score = max(5, round((1.0 - (decay_ratio ** 1.15)) * 100))

    t_remaining_window = max(0.0, round(t_effective - t_elapsed, 1))

    # 5. Cross-check with Donor's Stated Expiry Time
    hours_to_stated_expiry = None
    is_expired = False
    if expiry_time is not None:
        if expiry_time.tzinfo is None:
            expiry_time = expiry_time.replace(tzinfo=timezone.utc)
        hours_to_stated_expiry = round((expiry_time - now).total_seconds() / 3600.0, 1)

        if hours_to_stated_expiry <= 0:
            is_expired = True
            freshness_score = 5
            t_remaining_window = 0.0
        elif hours_to_stated_expiry < t_remaining_window:
            # Stated expiry is more stringent than heuristic estimate
            t_remaining_window = max(0.1, hours_to_stated_expiry)

    # 6. Categorize Freshness Label & Urgency
    if is_expired:
        freshness_label = "Expired / Unsafe"
        urgency_tier = "CRITICAL"
        urgency_score = 99
    elif t_remaining_window <= 2.0:
        freshness_label = "Critical / Consume Immediately"
        urgency_tier = "CRITICAL"
        urgency_score = 95
    elif t_remaining_window <= 4.0:
        freshness_label = "Moderate / Expedited Rescue"
        urgency_tier = "HIGH"
        urgency_score = 85
    elif t_remaining_window <= 8.0:
        freshness_label = "Fresh / Good Stability"
        urgency_tier = "MEDIUM"
        urgency_score = 65
    else:
        freshness_label = "Very Fresh / Highly Stable"
        urgency_tier = "LOW"
        urgency_score = 35

    # 7. Construct Transparent Factor Breakdown
    factors: List[Dict[str, str]] = [
        {
            "factor": "Food Perishability Tier",
            "value": f"{tier.value.upper()} Tier",
            "impact": f"{tier_reason} (Baseline ambient halflife: {t_base}h)"
        },
        {
            "factor": "Storage Condition",
            "value": storage_label,
            "impact": (
                "Decay slowed by 65% (cold chain)" if storage_key == "refrigerated"
                else "Thermal inhibition (maintained hot)" if storage_key == "hot_insulated"
                else "Standard ambient decay rate (1.0x)"
            )
        },
        {
            "factor": "Time Elapsed Since Cooking",
            "value": f"{t_elapsed:.1f} hours ago",
            "impact": f"Consumed ~{int(decay_ratio * 100)}% of effective shelf-life window"
        },
        {
            "factor": "Effective Safe Window",
            "value": f"{t_remaining_window:.1f} hours remaining",
            "impact": (
                "Past safe distribution limit" if is_expired
                else "Expedited dispatch required" if t_remaining_window <= 3.0
                else "Ample time for scheduled NGO distribution"
            )
        }
    ]

    if hours_to_stated_expiry is not None:
        factors.append({
            "factor": "Donor Specified Expiry",
            "value": f"{hours_to_stated_expiry:.1f} hours left" if not is_expired else "Past expiry time",
            "impact": "Donor's explicit expiration limit factored into remaining window"
        })

    return {
        "freshness_score": int(freshness_score),
        "freshness_label": freshness_label,
        "urgency_tier": urgency_tier,
        "urgency_score": int(urgency_score),
        "safe_window_hours": float(t_remaining_window),
        "perishability_tier": tier.value,
        "effective_total_hours": float(t_effective),
        "factors": factors,
        "disclaimer": DISCLAIMER_TEXT
    }
