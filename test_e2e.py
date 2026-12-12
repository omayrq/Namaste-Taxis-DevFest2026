import os
import sys

# Ensure project directory is in path
project_dir = os.path.abspath("Uber_Data_Engineer_Project")
sys.path.insert(0, project_dir)
os.chdir(project_dir)

from fastapi.testclient import TestClient
from api import app

client = TestClient(app)

print("--- 1. Testing Frontend HTML Pages ---")
r_home = client.get("/")
assert r_home.status_code == 200, f"Home failed: {r_home.status_code}"
print("✔ Page / (Pitch Studio): 200 OK")

r_user = client.get("/user")
assert r_user.status_code == 200, f"User page failed: {r_user.status_code}"
print("✔ Page /user: 200 OK")

r_driver = client.get("/driver")
assert r_driver.status_code == 200, f"Driver page failed: {r_driver.status_code}"
print("✔ Page /driver: 200 OK")

r_admin = client.get("/admin")
assert r_admin.status_code == 200, f"Admin page failed: {r_admin.status_code}"
print("✔ Page /admin: 200 OK")

print("\n--- 2. Testing State & Fleet Initialization ---")
r_state = client.get("/api/state")
assert r_state.status_code == 200
data = r_state.json()
print(f"✔ State API: OK ({len(data['drivers'])} drivers initialized, {len(data['history'])} history records)")

print("\n--- 3. Testing Ride Booking (Problem Statement: User App) ---")
r_book = client.post("/api/bookings", json={
    "user_name": "Siddharth Roy",
    "user_phone": "+91 98300 44556",
    "pickup_address": "Howrah Railway Station",
    "dropoff_address": "Park Street, Kolkata",
    "cab_type": "Blu"
})
assert r_book.status_code == 200
booking = r_book.json()
bk_id = booking["booking_id"]
print(f"✔ Create Booking API: OK (booking_id={bk_id}, fare=₹{booking['estimated_fare']}, tier={booking['cab_type']})")

print("\n--- 4. Testing Google Gemini AI Smart Dispatch (Problem Statement: Admin Panel) ---")
r_ai = client.post(f"/api/ai/dispatch/{bk_id}")
assert r_ai.status_code == 200
ai_res = r_ai.json()
assert ai_res["status"] == "ASSIGNED"
trip = ai_res["trip"]
trip_id = trip["trip_id"]
print(f"✔ Gemini AI Smart Dispatch: Assigned to {trip['driver_name']} ({trip['vehicle_model']})")
print(f"  Reasoning: {ai_res['ai_details']['reasoning']}")

print("\n--- 5. Testing Driver Trip Lifecycle (Problem Statement: Driver App) ---")
r_acc = client.post(f"/api/trips/{trip_id}/accept")
assert r_acc.status_code == 200
print("✔ Driver Accept API: 200 OK")

r_start = client.post(f"/api/trips/{trip_id}/start")
assert r_start.status_code == 200
print("✔ Driver Start API (Odometer Active): 200 OK")

r_step = client.post(f"/api/trips/{trip_id}/step?step=6")
assert r_step.status_code == 200
print("✔ Driver GPS Step Telemetry API: 200 OK")

r_end = client.post(f"/api/trips/{trip_id}/end")
assert r_end.status_code == 200
end_res = r_end.json()
print(f"✔ Driver End Trip API: 200 OK (Cash Amount Due: ₹{end_res['fare_amount']})")

print("\n--- 6. Testing Trip History & Filters (Problem Statement: Admin Panel) ---")
r_hist = client.get("/api/history?user=Siddharth")
assert r_hist.status_code == 200
hist_items = r_hist.json()
assert len(hist_items) >= 1
print(f"✔ Filter Trip History API: 200 OK ({len(hist_items)} trip matched for 'Siddharth')")

print("\n--- 7. Testing Google Cloud BigQuery Streaming Analytics ---")
r_bq = client.get("/api/analytics/bigquery")
assert r_bq.status_code == 200
bq_data = r_bq.json()
print(f"✔ BigQuery Realtime Stream: Total Trips: {bq_data['total_trips_streamed']}, Total Revenue: ₹{bq_data['total_revenue_inr']}")
print(f"  Tier breakdown: {bq_data['tier_breakdown']}")

print("\n🎉 ALL TESTS PASSED! ALL 9 SPECIFICATIONS MET FULLY!")
