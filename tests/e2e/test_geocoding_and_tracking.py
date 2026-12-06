import sys
import os

# Ensure backend module is in path
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT_DIR, "backend"))

from fastapi.testclient import TestClient
from app.main import app
from app.database import init_db

print("Initializing DB...")
init_db()

client = TestClient(app)

print("\n--- 1. Test Geocoding Search ---")
res_search = client.get("/api/geocoding/search?q=Anna Nagar Chennai")
print(f"Status: {res_search.status_code}")
search_data = res_search.json()
print(f"Found {len(search_data)} result(s):")
for r in search_data[:2]:
    print(f"  Name: {r.get('display_name')[:60]}... -> Lat: {r.get('lat')}, Lon: {r.get('lon')}")
assert res_search.status_code == 200
assert len(search_data) > 0
assert "lat" in search_data[0]
assert "lon" in search_data[0]

print("\n--- 2. Test Geocoding Reverse ---")
res_rev = client.get("/api/geocoding/reverse?lat=13.0850&lon=80.2101")
print(f"Status: {res_rev.status_code}")
rev_data = res_rev.json()
print(f"Reverse geocode: {rev_data.get('display_name')}")
assert res_rev.status_code == 200

print("\n--- 3. Test Donation Creation with Geocoded Coordinates ---")
payload = {
    "foodType": "Fresh Paneer Gravy",
    "quantity": 18.0,
    "unit": "plates",
    "pickupLocation": "Anna Nagar West, Chennai",
    "pickupLat": 13.0850,
    "pickupLng": 80.2101,
    "storageCondition": "ambient",
    "hoursSinceCooked": 1.5,
    "notes": "Kept warm in insulated hot box"
}
res_don = client.post("/api/donations", json=payload)
print(f"Status: {res_don.status_code}")
don_data = res_don.json()
print(f"Created donation ID: {don_data.get('id')}")
print(f"Pickup Location: {don_data.get('pickupLocation')}")
print(f"Pickup Lat: {don_data.get('pickupLat')}, Pickup Lng: {don_data.get('pickupLng')}")
assert res_don.status_code == 201
assert don_data.get("pickupLat") == 13.0850
assert don_data.get("pickupLng") == 80.2101

print("\n--- 4. Test NGO Dynamic Haversine Matching with Geocoded Coordinates ---")
res_ngo = client.get("/api/ngo/matches")
print(f"Status: {res_ngo.status_code}")
ngo_matches = res_ngo.json()
print(f"Retrieved {len(ngo_matches)} matches for NGO:")
for m in ngo_matches[:3]:
    print(f"  Item: {m.get('foodType')}, Dist: {m.get('distance')}, Tier: {m.get('expansionTier')}, Coords: ({m.get('pickupLat')}, {m.get('pickupLng')})")
assert res_ngo.status_code == 200

print("\n--- 5. Test Live Volunteer Location Broadcast & Retrieval ---")
res_loc_post = client.post("/api/volunteer/location", json={
    "lat": 13.0482,
    "lng": 80.2355,
    "accuracy": 8.5,
    "heading": 90.0,
    "speed": 18.2
})
print(f"Broadcast location status: {res_loc_post.status_code}")
print(f"Response: {res_loc_post.json()}")
assert res_loc_post.status_code == 200

res_loc_get = client.get("/api/volunteer/location")
print(f"Fetch location status: {res_loc_get.status_code}")
loc_data = res_loc_get.json()
print(f"Current live courier position: {loc_data}")
assert loc_data.get("is_live") is True
assert loc_data.get("lat") == 13.0482

print("\n--- 6. Test Active Pickup with Real Coordinates & Dynamic ETA ---")
res_active = client.get("/api/volunteer/active")
print(f"Status: {res_active.status_code}")
if res_active.status_code == 200 and res_active.json():
    act_data = res_active.json()
    print(f"Mission: {act_data.get('foodType')}")
    print(f"Courier: {act_data.get('volunteerLocation')}")
    print(f"Donor Pin: {act_data.get('donorLocation')}")
    print(f"NGO Pin: {act_data.get('ngoLocation')}")
    print(f"Total Dist: {act_data.get('totalDistance')}, ETA: {act_data.get('estimatedTime')}")

print("\nALL TESTS PASSED SUCCESSFULLY!")
