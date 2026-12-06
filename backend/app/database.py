import logging
import random
import socket
from datetime import datetime, timedelta, timezone
from typing import Generator, Tuple
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from .config import settings
from .models.base import Base
# Import all models so Base.metadata knows about them
from .models import Donation, User, AuditLog, Notification
from .utils.security import hash_password

logger = logging.getLogger("resq_backend.database")

engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10,
    connect_args={"connect_timeout": 2} if settings.DATABASE_URL.startswith("postgresql") else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db() -> Generator[Session, None, None]:
    """FastAPI route dependency to yield a database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def check_db_connection() -> Tuple[bool, str]:
    """Non-blocking probe to verify PostgreSQL connectivity."""
    try:
        target_part = settings.DATABASE_URL.split("@")[-1].split("/")[0] if "@" in settings.DATABASE_URL else "127.0.0.1:5432"
        host = target_part.split(":")[0] if ":" in target_part else target_part
        port = int(target_part.split(":")[1]) if ":" in target_part else 5432

        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(0.5)
        res = sock.connect_ex((host, port))
        sock.close()

        if res != 0:
            return False, f"Cannot connect to PostgreSQL at {host}:{port} (socket code {res})"

        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True, "Connected to PostgreSQL"
    except Exception as exc:
        first_line = str(exc).splitlines()[0] if str(exc) else "Unknown error"
        return False, f"PostgreSQL unavailable: {first_line}"

def _run_schema_migrations():
    """Safely adds newly introduced columns to existing PostgreSQL tables."""
    statements = [
        "ALTER TABLE users ADD COLUMN IF NOT EXISTS address VARCHAR(500);",
        "ALTER TABLE users ADD COLUMN IF NOT EXISTS lat DOUBLE PRECISION;",
        "ALTER TABLE users ADD COLUMN IF NOT EXISTS lng DOUBLE PRECISION;",
        "ALTER TABLE users ADD COLUMN IF NOT EXISTS is_available BOOLEAN NOT NULL DEFAULT TRUE;",
        "ALTER TABLE users ADD COLUMN IF NOT EXISTS vehicle_info VARCHAR(255);",
        "ALTER TABLE users ADD COLUMN IF NOT EXISTS capacity_kg DOUBLE PRECISION DEFAULT 500.0;",
        "ALTER TABLE users ADD COLUMN IF NOT EXISTS last_location_at TIMESTAMPTZ;",
        "ALTER TABLE donations ADD COLUMN IF NOT EXISTS donor_id INTEGER REFERENCES users(id) ON DELETE SET NULL;",
        "ALTER TABLE donations ADD COLUMN IF NOT EXISTS ngo_id INTEGER REFERENCES users(id) ON DELETE SET NULL;",
        "ALTER TABLE donations ADD COLUMN IF NOT EXISTS volunteer_id INTEGER REFERENCES users(id) ON DELETE SET NULL;",
        "ALTER TABLE donations ADD COLUMN IF NOT EXISTS pickup_lat DOUBLE PRECISION;",
        "ALTER TABLE donations ADD COLUMN IF NOT EXISTS pickup_lng DOUBLE PRECISION;",
        "ALTER TABLE donations ADD COLUMN IF NOT EXISTS search_radius_km DOUBLE PRECISION NOT NULL DEFAULT 5.0;",
        "ALTER TABLE donations ADD COLUMN IF NOT EXISTS reroute_count INTEGER NOT NULL DEFAULT 0;",
        "ALTER TABLE donations ADD COLUMN IF NOT EXISTS declined_ngo_ids TEXT;",
        "ALTER TABLE donations ADD COLUMN IF NOT EXISTS handover_otp VARCHAR(10);",
        "ALTER TABLE donations ADD COLUMN IF NOT EXISTS pod_photo_url VARCHAR(1000);",
        "ALTER TABLE donations ADD COLUMN IF NOT EXISTS pod_verified_at TIMESTAMPTZ;",
    ]
    with engine.connect() as conn:
        for stmt in statements:
            try:
                conn.execute(text(stmt))
            except Exception as exc:
                logger.debug(f"Migration notice for '{stmt}': {exc}")
        conn.commit()

def seed_demo_users_if_empty():
    """Seeds demo Donor, multiple NGOs with real geo-coordinates, Volunteers, and Admin."""
    try:
        db = SessionLocal()
        seed_accounts = [
            {
                "email": "donor@resq.org",
                "password": "donor123",
                "full_name": "Chef Ramesh",
                "role": "DONOR",
                "organization_name": "Green Harvest Bakery",
                "phone": "+91 98765 11223",
                "address": "124 Market Road, T. Nagar, Chennai",
                "lat": 13.0418,
                "lng": 80.2341,
                "is_available": True,
                "vehicle_info": None,
                "capacity_kg": None,
            },
            {
                "email": "ngo@resq.org",
                "password": "ngo123",
                "full_name": "Sister Mary",
                "role": "NGO",
                "organization_name": "Hope Foundation",
                "phone": "+91 98765 99887",
                "address": "45 Cross Street, Anna Nagar, Chennai",
                "lat": 13.0850,
                "lng": 80.2101,
                "is_available": True,
                "vehicle_info": None,
                "capacity_kg": 500.0,
            },
            {
                "email": "ngo2@resq.org",
                "password": "ngo123",
                "full_name": "Meenakshi Sundaram",
                "role": "NGO",
                "organization_name": "Anbu Illam Orphanage",
                "phone": "+91 98402 34567",
                "address": "18 Ormes Road, Kilpauk, Chennai",
                "lat": 13.0780,
                "lng": 80.2430,
                "is_available": True,
                "vehicle_info": None,
                "capacity_kg": 300.0,
            },
            {
                "email": "ngo3@resq.org",
                "password": "ngo123",
                "full_name": "Karthik Narayanan",
                "role": "NGO",
                "organization_name": "Karunai Food Bank & Shelter",
                "phone": "+91 98403 88990",
                "address": "12 Usman Road, T. Nagar, Chennai",
                "lat": 13.0420,
                "lng": 80.2310,
                "is_available": True,
                "vehicle_info": None,
                "capacity_kg": 800.0,
            },
            {
                "email": "ngo4@resq.org",
                "password": "ngo123",
                "full_name": "Revathi Krishnan",
                "role": "NGO",
                "organization_name": "Aram Seiya Virumbu Community Kitchen",
                "phone": "+91 98404 11223",
                "address": "84 Kutchery Road, Mylapore, Chennai",
                "lat": 13.0330,
                "lng": 80.2670,
                "is_available": True,
                "vehicle_info": None,
                "capacity_kg": 400.0,
            },
            {
                "email": "volunteer@resq.org",
                "password": "volunteer123",
                "full_name": "Arun Kumar",
                "role": "VOLUNTEER",
                "organization_name": "ResQ Express Delivery",
                "phone": "+91 98765 43210",
                "address": "T. Nagar Hub, Chennai",
                "lat": 13.0450,
                "lng": 80.2310,
                "is_available": True,
                "vehicle_info": "Motorcycle (TN-09-CB-4321)",
                "capacity_kg": 40.0,
            },
            {
                "email": "admin@resq.org",
                "password": "admin123",
                "full_name": "System Admin",
                "role": "ADMIN",
                "organization_name": "ResQ Platform HQ",
                "phone": "+91 98765 00000",
                "address": "ResQ Operations HQ, Guindy, Chennai",
                "lat": 13.0067,
                "lng": 80.2025,
                "is_available": True,
                "vehicle_info": None,
                "capacity_kg": None,
            },
        ]

        created_any = False
        for acc in seed_accounts:
            existing = db.query(User).filter(User.email == acc["email"]).first()
            if not existing:
                db.add(User(
                    email=acc["email"],
                    hashed_password=hash_password(acc["password"]),
                    full_name=acc["full_name"],
                    role=acc["role"],
                    organization_name=acc["organization_name"],
                    phone=acc["phone"],
                    address=acc["address"],
                    lat=acc["lat"],
                    lng=acc["lng"],
                    is_available=acc["is_available"],
                    vehicle_info=acc["vehicle_info"],
                    capacity_kg=acc["capacity_kg"],
                    is_active=True
                ))
                created_any = True
            else:
                # Backfill coordinates/address on existing demo users if missing
                if existing.lat is None or existing.lng is None:
                    existing.lat = acc["lat"]
                    existing.lng = acc["lng"]
                if not existing.address:
                    existing.address = acc["address"]
                if acc["vehicle_info"] and not existing.vehicle_info:
                    existing.vehicle_info = acc["vehicle_info"]
                if acc["capacity_kg"] and not existing.capacity_kg:
                    existing.capacity_kg = acc["capacity_kg"]

        db.commit()
        if created_any:
            logger.info("Seeded/verified initial NGO, Donor, Volunteer, and Admin accounts in PostgreSQL.")
        db.close()
    except Exception as exc:
        logger.warning(f"Could not seed demo users: {exc}")

def seed_demo_donations_if_empty():
    """Seeds initial demonstration donations into PostgreSQL and backfills foreign keys."""
    try:
        db = SessionLocal()
        donor_user = db.query(User).filter(User.email == "donor@resq.org").first()
        ngo_user = db.query(User).filter(User.email == "ngo@resq.org").first()
        vol_user = db.query(User).filter(User.email == "volunteer@resq.org").first()

        if db.query(Donation).count() == 0:
            logger.info("Seeding initial demonstration donations into PostgreSQL...")
            now = datetime.now(timezone.utc)
            demo_items = [
                Donation(
                    donor_id=donor_user.id if donor_user else None,
                    food_type="Assorted Bread and Pastries",
                    quantity=15.0,
                    unit="kg",
                    status="Posted",
                    pickup_location="124 Market Road, T. Nagar",
                    pickup_lat=13.0418,
                    pickup_lng=80.2341,
                    expiry_time=now + timedelta(hours=24),
                    notes="Freshly baked morning batch",
                    image_url="https://images.unsplash.com/photo-1509440159596-0249088772ff?auto=format&fit=crop&q=80&w=400&h=300",
                    freshness_estimate="High",
                    urgency_score=75,
                    search_radius_km=5.0,
                ),
                Donation(
                    donor_id=donor_user.id if donor_user else None,
                    ngo_id=ngo_user.id if ngo_user else None,
                    volunteer_id=vol_user.id if vol_user else None,
                    food_type="Cooked Rice and Curry",
                    quantity=50.0,
                    unit="plates",
                    status="Matched",
                    matched_ngo="Hope Foundation",
                    assigned_volunteer="Arun Kumar",
                    handover_otp="4829",
                    pickup_location="78 Cathedral Road, Gopalapuram",
                    pickup_lat=13.0525,
                    pickup_lng=80.2512,
                    expiry_time=now + timedelta(hours=12),
                    notes="Banquet surplus packed in thermal containers",
                    image_url="https://images.unsplash.com/photo-1512152272829-e3139592d56f?auto=format&fit=crop&q=80&w=400&h=300",
                    freshness_estimate="Medium",
                    urgency_score=84,
                    search_radius_km=5.0,
                ),
                Donation(
                    donor_id=donor_user.id if donor_user else None,
                    ngo_id=ngo_user.id if ngo_user else None,
                    volunteer_id=vol_user.id if vol_user else None,
                    food_type="Fresh Vegetables",
                    quantity=20.0,
                    unit="kg",
                    status="Delivered",
                    matched_ngo="Hope Foundation",
                    assigned_volunteer="Arun Kumar",
                    handover_otp="7314",
                    pod_verified_at=now - timedelta(hours=2),
                    pickup_location="55 1st Main Rd, Kilpauk",
                    pickup_lat=13.0780,
                    pickup_lng=80.2430,
                    expiry_time=now + timedelta(hours=48),
                    notes="Crated fresh produce",
                    image_url="https://images.unsplash.com/photo-1540420773420-3366772f4999?auto=format&fit=crop&q=80&w=400&h=300",
                    freshness_estimate="High",
                    urgency_score=40,
                    search_radius_km=5.0,
                ),
                Donation(
                    donor_id=donor_user.id if donor_user else None,
                    ngo_id=ngo_user.id if ngo_user else None,
                    volunteer_id=vol_user.id if vol_user else None,
                    food_type="Canned Soup",
                    quantity=100.0,
                    unit="liters",
                    status="Delivered",
                    matched_ngo="Hope Foundation",
                    assigned_volunteer="Arun Kumar",
                    handover_otp="9152",
                    pod_verified_at=now - timedelta(days=1),
                    pickup_location="200 Anna Salai, Guindy",
                    pickup_lat=13.0067,
                    pickup_lng=80.2025,
                    expiry_time=now + timedelta(days=90),
                    notes="Sealed commercial cans",
                    image_url="https://images.unsplash.com/photo-1547592166-23ac45744acd?auto=format&fit=crop&q=80&w=400&h=300",
                    freshness_estimate="High",
                    urgency_score=20,
                    search_radius_km=5.0,
                ),
            ]
            db.add_all(demo_items)
            db.commit()
        else:
            # Backfill missing foreign keys and OTPs on existing records
            donations = db.query(Donation).all()
            dirty = False
            for d in donations:
                if d.donor_id is None and donor_user:
                    d.donor_id = donor_user.id
                    dirty = True
                if d.matched_ngo and d.ngo_id is None:
                    matched_u = db.query(User).filter(
                        User.role == "NGO",
                        User.organization_name == d.matched_ngo
                    ).first() or ngo_user
                    if matched_u:
                        d.ngo_id = matched_u.id
                        dirty = True
                if d.status in ("Matched", "Picked Up") and not d.handover_otp:
                    d.handover_otp = f"{random.randint(1000, 9999)}"
                    dirty = True
                if d.assigned_volunteer and d.volunteer_id is None and vol_user:
                    d.volunteer_id = vol_user.id
                    dirty = True
            if dirty:
                db.commit()
        db.close()
    except Exception as exc:
        logger.warning(f"Could not seed/backfill demo donations: {exc}")

def init_db() -> bool:
    """Creates database tables, applies safe column migrations, and seeds demo data."""
    is_connected, msg = check_db_connection()
    if is_connected:
        try:
            Base.metadata.create_all(bind=engine)
            _run_schema_migrations()
            logger.info("Database tables & migrations verified successfully.")
            seed_demo_users_if_empty()
            seed_demo_donations_if_empty()
            return True
        except Exception as exc:
            logger.warning(f"Could not auto-create tables: {exc}")
            return False
    else:
        logger.warning(f"Skipping table creation (database not connected): {msg}")
        return False
