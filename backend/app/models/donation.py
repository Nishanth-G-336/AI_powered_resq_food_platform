from sqlalchemy import Column, Integer, Float, String, Text, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
from .base import Base

class Donation(Base):
    __tablename__ = "donations"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    donor_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    ngo_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    volunteer_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)

    food_type = Column(String(255), nullable=False)
    quantity = Column(Float, nullable=False)
    unit = Column(String(50), nullable=False, default="kg")
    status = Column(String(50), nullable=False, default="Posted")
    pickup_location = Column(String(500), nullable=True)
    pickup_lat = Column(Float, nullable=True)
    pickup_lng = Column(Float, nullable=True)
    expiry_time = Column(DateTime(timezone=True), nullable=True)
    notes = Column(Text, nullable=True)
    image_url = Column(String(1000), nullable=True)
    matched_ngo = Column(String(255), nullable=True)
    assigned_volunteer = Column(String(255), nullable=True)

    # Dynamic Escalation & Failover Tracking
    search_radius_km = Column(Float, nullable=False, default=5.0)
    reroute_count = Column(Integer, nullable=False, default=0)
    declined_ngo_ids = Column(Text, nullable=True)

    # Proof of Delivery (PoD) Fields
    handover_otp = Column(String(10), nullable=True)
    pod_photo_url = Column(String(1000), nullable=True)
    pod_verified_at = Column(DateTime(timezone=True), nullable=True)

    # 18-class AI category suggestion (does NOT predict freshness/safety)
    predicted_category = Column(String(100), nullable=True)

    # Hybrid freshness heuristic metadata
    freshness_estimate = Column(String(100), nullable=True)
    urgency_score = Column(Integer, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    donor = relationship("User", foreign_keys=[donor_id], lazy="joined")
    ngo = relationship("User", foreign_keys=[ngo_id], lazy="joined")
    volunteer = relationship("User", foreign_keys=[volunteer_id], lazy="joined")
