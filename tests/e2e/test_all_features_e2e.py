import io
import os
import sys
from PIL import Image

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT_DIR, "backend"))

from fastapi.testclient import TestClient
from app.main import app
from app.database import init_db

print("Initializing PostgreSQL DB & running migrations...")
init_db()

client = TestClient(app)

def make_sample_jpg() -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (64, 64), color=(34, 197, 94)).save(buf, format="JPEG")
    buf.seek(0)
    return buf.read()

print("\n=== 1. RBAC SECURITY & AUTHENTICATION CHECKS ===")
assert client.get("/api/donations").status_code == 401
assert client.get("/api/admin/metrics").status_code == 401
assert client.get("/api/ngo/matches").status_code == 401
assert client.get("/api/volunteer/active").status_code == 401

donor_tok = client.post("/api/auth/login", json={"email": "donor@resq.org", "password": "donor123"}).json()["accessToken"]
ngo_tok = client.post("/api/auth/login", json={"email": "ngo@resq.org", "password": "ngo123"}).json()["accessToken"]
vol_tok = client.post("/api/auth/login", json={"email": "volunteer@resq.org", "password": "volunteer123"}).json()["accessToken"]
adm_tok = client.post("/api/auth/login", json={"email": "admin@resq.org", "password": "admin123"}).json()["accessToken"]

h_donor = {"Authorization": f"Bearer {donor_tok}"}
h_ngo = {"Authorization": f"Bearer {ngo_tok}"}
h_vol = {"Authorization": f"Bearer {vol_tok}"}
h_adm = {"Authorization": f"Bearer {adm_tok}"}

# Cross-role forbidden checks
assert client.get("/api/admin/metrics", headers=h_donor).status_code == 403
assert client.get("/api/ngo/matches", headers=h_donor).status_code == 403
assert client.post("/api/donations", json={"foodType": "Test", "quantity": 1}, headers=h_ngo).status_code == 403
print("RBAC boundaries (401 unauthenticated / 403 cross-role) PASSED.")

print("\n=== 2. PERSISTENT IMAGE UPLOAD + GEOCODED DONATION CREATION ===")
up_res = client.post(
    "/api/uploads/image?category=donations",
    files={"file": ("meal.jpg", make_sample_jpg(), "image/jpeg")},
    headers=h_donor
)
assert up_res.status_code == 200, up_res.text
img_url = up_res.json()["fullUrl"]
print("Uploaded Food Image URL:", img_url)

don_res = client.post(
    "/api/donations",
    json={
        "foodType": "Veg Pulao Banquet Tray",
        "quantity": 25.0,
        "unit": "plates",
        "pickupLocation": "T. Nagar, Chennai",
        "pickupLat": 13.0418,
        "pickupLng": 80.2341,
        "storageCondition": "ambient",
        "hoursSinceCooked": 1.0,
        "imageUrl": img_url
    },
    headers=h_donor
)
assert don_res.status_code == 201, don_res.text
don_id = don_res.json()["id"]
# Handover OTP must remain hidden from Donor prior to delivery
assert don_res.json().get("handoverOtp") is None
print(f"Created Geocoded Donation #{don_id} owned by donor_id={don_res.json().get('donorId')}")

print("\n=== 3. NGO CLAIM + 4-DIGIT HANDOVER OTP GENERATION ===")
matches = client.get("/api/ngo/matches", headers=h_ngo).json()
assert any(m["donationId"] == str(don_id) for m in matches)

acc_res = client.post(f"/api/ngo/matches/{don_id}/accept", headers=h_ngo)
assert acc_res.status_code == 200, acc_res.text
handover_otp = acc_res.json()["handoverOtp"]
assert handover_otp and len(handover_otp) == 4
print(f"NGO Claimed Donation #{don_id}; Handover OTP issued: {handover_otp}")

print("\n=== 4. VOLUNTEER DISPATCH, LIVE GPS TELEMETRY & PICKUP ===")
loc_res = client.post("/api/volunteer/location", json={"lat": 13.0460, "lng": 80.2320, "accuracy": 6.0}, headers=h_vol)
assert loc_res.status_code == 200
avail = client.get("/api/volunteer/available", headers=h_vol).json()
assert any(a["donationId"] == don_id for a in avail)

accept_vol = client.post("/api/volunteer/accept", json={"donationId": don_id}, headers=h_vol)
assert accept_vol.status_code == 200, accept_vol.text

pickup_res = client.post("/api/volunteer/update-stage", json={"donationId": don_id, "stage": "PICKED_UP"}, headers=h_vol)
assert pickup_res.status_code == 200
assert pickup_res.json()["pickup"]["stage"] == "PICKED_UP"
print(f"Volunteer picked up PK-{don_id}")

print("\n=== 5. PROOF OF DELIVERY (WRONG OTP REJECTED, VALID OTP + PHOTO ACCEPTED) ===")
pod_up = client.post(
    "/api/uploads/image?category=pod",
    files={"file": ("pod.jpg", make_sample_jpg(), "image/jpeg")},
    headers=h_vol
)
assert pod_up.status_code == 200
pod_url = pod_up.json()["fullUrl"]

wrong_otp = "0000" if handover_otp != "0000" else "9999"
bad_deliv = client.post(
    "/api/volunteer/update-stage",
    json={"donationId": don_id, "stage": "DELIVERED", "otp": wrong_otp, "podPhotoUrl": pod_url},
    headers=h_vol
)
assert bad_deliv.status_code == 400
print("Wrong OTP rejected cleanly (HTTP 400).")

good_deliv = client.post(
    "/api/volunteer/update-stage",
    json={"donationId": don_id, "stage": "DELIVERED", "otp": handover_otp, "podPhotoUrl": pod_url},
    headers=h_vol
)
assert good_deliv.status_code == 200, good_deliv.text
assert good_deliv.json()["pickup"]["stage"] == "DELIVERED"
assert good_deliv.json()["pickup"]["podPhotoUrl"] == pod_url
print(f"PoD Verified Delivery PK-{don_id} PASSED!")

print("\n=== 6. CSR / SECTION 80G IMPACT CERTIFICATE PDF GENERATION ===")
pdf_res = client.get(f"/api/certificates/donation/{don_id}/pdf", headers=h_donor)
assert pdf_res.status_code == 200
assert pdf_res.headers.get("content-type", "").startswith("application/pdf")
assert pdf_res.content[:4] == b"%PDF"
print(f"Generated CSR Impact Certificate PDF ({len(pdf_res.content)} bytes) PASSED!")

print("\n=== 7. NOTIFICATIONS, AUDIT LOGS & BACKGROUND ESCALATION SWEEP ===")
notif_res = client.get("/api/notifications", headers=h_donor)
assert notif_res.status_code == 200
assert len(notif_res.json()["items"]) > 0
print(f"Donor notifications fetched: {len(notif_res.json()['items'])} items.")

audit_res = client.get("/api/admin/audit-logs", headers=h_adm)
assert audit_res.status_code == 200
actions = {e["action"] for e in audit_res.json() if e.get("donationId") == don_id}
expected_actions = {"DONATION_CREATED", "NGO_ACCEPTED", "VOLUNTEER_ACCEPTED", "VOLUNTEER_PICKED_UP", "POD_VERIFIED_DELIVERED"}
assert expected_actions.issubset(actions), f"Missing audit actions: {expected_actions - actions}"
print(f"Audit log actions verified: {sorted(actions)}")

sweep_res = client.post("/api/admin/run-escalation-sweep", headers=h_adm)
assert sweep_res.status_code == 200
print("Background Escalation Sweep result:", sweep_res.json()["summary"])

print("\nALL END-TO-END TESTS PASSED 100%!")
