from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, ConfigDict, Field, AliasChoices

class UserBase(BaseModel):
    email: EmailStr
    full_name: str = Field(
        ...,
        min_length=2,
        max_length=255,
        validation_alias=AliasChoices("fullName", "full_name"),
        serialization_alias="fullName",
        description="User's real or display name"
    )
    role: str = Field(
        default="DONOR",
        description="Role: DONOR, NGO, VOLUNTEER, or ADMIN"
    )
    organization_name: Optional[str] = Field(
        None,
        max_length=255,
        validation_alias=AliasChoices("organizationName", "organization_name"),
        serialization_alias="organizationName",
        description="Affiliated organization (e.g. bakery or foundation)"
    )
    phone: Optional[str] = Field(None, max_length=50)
    address: Optional[str] = Field(None, max_length=500)
    lat: Optional[float] = None
    lng: Optional[float] = None
    is_available: bool = Field(
        default=True,
        validation_alias=AliasChoices("isAvailable", "is_available"),
        serialization_alias="isAvailable"
    )
    vehicle_info: Optional[str] = Field(
        None,
        validation_alias=AliasChoices("vehicleInfo", "vehicle_info"),
        serialization_alias="vehicleInfo"
    )
    capacity_kg: Optional[float] = Field(
        None,
        validation_alias=AliasChoices("capacityKg", "capacity_kg"),
        serialization_alias="capacityKg"
    )

    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True,
        extra="ignore"
    )

class UserCreate(UserBase):
    password: str = Field(..., min_length=6, description="Password at least 6 characters")

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(UserBase):
    id: int
    is_active: bool = Field(True, serialization_alias="isActive")
    created_at: Optional[datetime] = Field(None, serialization_alias="createdAt")

    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True,
        extra="ignore"
    )

class TokenResponse(BaseModel):
    access_token: str = Field(..., serialization_alias="accessToken")
    token_type: str = Field(default="bearer", serialization_alias="tokenType")
    user: UserResponse

    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True,
        extra="ignore"
    )
