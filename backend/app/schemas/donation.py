from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, ConfigDict, Field, AliasChoices, field_validator

class FreshnessFactor(BaseModel):
    factor: str
    value: str
    impact: str

class FreshnessRequest(BaseModel):
    food_type: str = Field(
        ...,
        validation_alias=AliasChoices("foodType", "food_type"),
        serialization_alias="foodType",
        description="Name or description of food"
    )
    category: Optional[str] = Field(None, description="Category identifier or 18-class model prediction")
    storage_condition: Optional[str] = Field(
        "ambient",
        validation_alias=AliasChoices("storageCondition", "storage_condition"),
        serialization_alias="storageCondition",
        description="Thermal storage condition: ambient, refrigerated, hot_insulated"
    )
    cooked_at: Optional[datetime] = Field(
        None,
        validation_alias=AliasChoices("cookedAt", "cooked_at"),
        serialization_alias="cookedAt",
        description="Preparation timestamp"
    )
    hours_since_cooked: Optional[float] = Field(
        None,
        validation_alias=AliasChoices("hoursSinceCooked", "hours_since_cooked"),
        serialization_alias="hoursSinceCooked",
        description="Approximate hours elapsed since cooking"
    )
    expiry_time: Optional[datetime] = Field(
        None,
        validation_alias=AliasChoices("expiryTime", "expiry_time"),
        serialization_alias="expiryTime",
        description="Estimated safe consumption expiry time"
    )

    @field_validator("cooked_at", "expiry_time", mode="before")
    @classmethod
    def clean_empty_datetime(cls, v):
        if v == "" or v is None:
            return None
        return v

    model_config = ConfigDict(
        populate_by_name=True,
        extra="ignore"
    )

class FreshnessResponse(BaseModel):
    freshness_score: int = Field(..., serialization_alias="freshnessScore")
    freshness_label: str = Field(..., serialization_alias="freshnessLabel")
    urgency_tier: str = Field(..., serialization_alias="urgencyTier")
    urgency_score: int = Field(..., serialization_alias="urgencyScore")
    safe_window_hours: float = Field(..., serialization_alias="safeWindowHours")
    perishability_tier: str = Field(..., serialization_alias="perishabilityTier")
    effective_total_hours: float = Field(..., serialization_alias="effectiveTotalHours")
    factors: List[FreshnessFactor]
    disclaimer: str

    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True
    )

class DonationBase(BaseModel):
    food_type: str = Field(
        ...,
        min_length=2,
        max_length=255,
        validation_alias=AliasChoices("foodType", "food_type"),
        serialization_alias="foodType",
        description="Name or description of food"
    )
    quantity: float = Field(..., gt=0, description="Quantity of food")
    unit: str = Field(default="kg", max_length=50, description="Unit (kg, plates, liters, etc.)")
    pickup_location: Optional[str] = Field(
        None,
        max_length=500,
        validation_alias=AliasChoices("pickupLocation", "pickup_location"),
        serialization_alias="pickupLocation",
        description="Address for pickup"
    )
    pickup_lat: Optional[float] = Field(
        None,
        validation_alias=AliasChoices("pickupLat", "pickup_lat"),
        serialization_alias="pickupLat",
        description="Geocoded latitude of pickup location"
    )
    pickup_lng: Optional[float] = Field(
        None,
        validation_alias=AliasChoices("pickupLng", "pickup_lng"),
        serialization_alias="pickupLng",
        description="Geocoded longitude of pickup location"
    )
    expiry_time: Optional[datetime] = Field(
        None,
        validation_alias=AliasChoices("expiryTime", "expiry_time"),
        serialization_alias="expiryTime",
        description="Expected safe consumption limit"
    )
    notes: Optional[str] = Field(None, description="Special storage or handling instructions")
    image_url: Optional[str] = Field(
        None,
        max_length=1000,
        validation_alias=AliasChoices("imageUrl", "image_url"),
        serialization_alias="imageUrl",
        description="URL or path to uploaded food photo"
    )
    predicted_category: Optional[str] = Field(
        None,
        max_length=100,
        validation_alias=AliasChoices("predictedCategory", "predicted_category"),
        serialization_alias="predictedCategory",
        description="Model suggested food category"
    )

    storage_condition: Optional[str] = Field(
        "ambient",
        max_length=50,
        validation_alias=AliasChoices("storageCondition", "storage_condition"),
        serialization_alias="storageCondition",
        description="Thermal storage condition: ambient, refrigerated, hot_insulated"
    )
    cooked_at: Optional[datetime] = Field(
        None,
        validation_alias=AliasChoices("cookedAt", "cooked_at"),
        serialization_alias="cookedAt",
        description="When the food was cooked / prepared"
    )
    hours_since_cooked: Optional[float] = Field(
        None,
        validation_alias=AliasChoices("hoursSinceCooked", "hours_since_cooked"),
        serialization_alias="hoursSinceCooked",
        description="Hours elapsed since preparation"
    )
    freshness_estimate: Optional[str] = Field(
        None,
        max_length=100,
        validation_alias=AliasChoices("freshnessEstimate", "freshness_estimate"),
        serialization_alias="freshnessEstimate",
        description="Heuristic freshness estimate"
    )
    urgency_score: Optional[int] = Field(
        None,
        validation_alias=AliasChoices("urgencyScore", "urgency_score"),
        serialization_alias="urgencyScore",
        description="Urgency triage score (0-100)"
    )

    @field_validator("expiry_time", "cooked_at", mode="before")
    @classmethod
    def clean_empty_date(cls, v):
        if v == "" or v is None:
            return None
        return v

    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True,
        extra="ignore"
    )

class DonationCancelRequest(BaseModel):
    reason: Optional[str] = Field(
        "Cancelled by donor: food quality compromised or collected directly",
        description="Reason for cancellation"
    )

class DonationCreate(DonationBase):
    pass

class DonationUpdate(BaseModel):
    status: Optional[str] = None
    matched_ngo: Optional[str] = None
    assigned_volunteer: Optional[str] = None
    notes: Optional[str] = None
    predicted_category: Optional[str] = None
    freshness_estimate: Optional[str] = None
    urgency_score: Optional[int] = None

class DonationResponse(DonationBase):
    id: int
    donor_id: Optional[int] = Field(None, serialization_alias="donorId")
    ngo_id: Optional[int] = Field(None, serialization_alias="ngoId")
    volunteer_id: Optional[int] = Field(None, serialization_alias="volunteerId")
    status: str
    matched_ngo: Optional[str] = Field(None, serialization_alias="matchedNgo")
    assigned_volunteer: Optional[str] = Field(None, serialization_alias="assignedVolunteer")
    search_radius_km: float = Field(5.0, serialization_alias="searchRadiusKm")
    reroute_count: int = Field(0, serialization_alias="rerouteCount")
    handover_otp: Optional[str] = Field(None, serialization_alias="handoverOtp")
    pod_photo_url: Optional[str] = Field(None, serialization_alias="podPhotoUrl")
    pod_verified_at: Optional[datetime] = Field(None, serialization_alias="podVerifiedAt")
    predicted_category: Optional[str] = Field(None, serialization_alias="predictedCategory")
    freshness_estimate: Optional[str] = Field(None, serialization_alias="freshnessEstimate")
    urgency_score: Optional[int] = Field(None, serialization_alias="urgencyScore")
    created_at: Optional[datetime] = Field(None, serialization_alias="createdAt")
    updated_at: Optional[datetime] = Field(None, serialization_alias="updatedAt")

    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True,
        extra="ignore"
    )
