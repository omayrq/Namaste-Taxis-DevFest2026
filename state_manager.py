import uuid
from datetime import datetime
from typing import Dict, Any, List, Optional
from google_services.maps_config import calculate_distance_km, generate_route_waypoints, DEFAULT_CENTER, LANDMARKS
from google_services.bigquery_pipeline import bigquery_pipeline

class RideStateManager:
    def __init__(self):
        self.drivers: Dict[str, Dict[str, Any]] = {}
        self.bookings: Dict[str, Dict[str, Any]] = {}
        self.trips: Dict[str, Dict[str, Any]] = {}
        self.trip_history: List[Dict[str, Any]] = []
        self._initialize_default_fleet()

    def _initialize_default_fleet(self):
        """Initializes default drivers covering Classic, Blu, and Deluxe tiers."""
        default_drivers = [
            {
                "driver_id": "drv-001",
                "username": "rajesh_driver",
                "password": "password123",
                "name": "Rajesh Kumar",
                "phone": "+91 98301 22345",
                "cab_type": "Classic",
                "vehicle_model": "Maruti Swift Dzire",
                "vehicle_number": "WB-02-AK-4412",
                "rating": 4.85,
                "status": "Available",
                "coords": [22.5742, 88.3685], # Near Central Kolkata
                "current_trip_id": None
            },
            {
                "driver_id": "drv-002",
                "username": "priya_driver",
                "password": "password123",
                "name": "Priya Sharma",
                "phone": "+91 98310 99812",
                "cab_type": "Blu",
                "vehicle_model": "Tata Nexon EV (100% Electric)",
                "vehicle_number": "WB-06-EV-9021",
                "rating": 4.92,
                "status": "Available",
                "coords": [22.5680, 88.3550], # Near Park St
                "current_trip_id": None
            },
            {
                "driver_id": "drv-003",
                "username": "amit_driver",
                "password": "password123",
                "name": "Amit Sengupta",
                "phone": "+91 98322 11098",
                "cab_type": "Deluxe",
                "vehicle_model": "Toyota Camry Hybrid (Executive)",
                "vehicle_number": "WB-01-LX-7700",
                "rating": 4.98,
                "status": "Available",
                "coords": [22.5800, 88.3750], # Near Salt Lake bypass
                "current_trip_id": None
            },
            {
                "driver_id": "drv-004",
                "username": "bikram_driver",
                "password": "password123",
                "name": "Bikram Das",
                "phone": "+91 98300 55432",
                "cab_type": "Classic",
                "vehicle_model": "Hyundai Aura Sedan",
                "vehicle_number": "WB-04-TR-3129",
                "rating": 4.78,
                "status": "Available",
                "coords": [22.5530, 88.3490], # Near Victoria
                "current_trip_id": None
            }
        ]
        for d in default_drivers:
            self.drivers[d["driver_id"]] = d

        # Seed initial historical trips for instant Admin history view
        self.trip_history = [
            {
                "trip_id": "trip-hist-1",
                "booking_id": "book-hist-1",
                "passenger_name": "Arjun Roy",
                "passenger_phone": "+91 98765 43210",
                "driver_id": "drv-001",
                "driver_name": "Rajesh Kumar",
                "cab_type": "Classic",
                "vehicle_number": "WB-02-AK-4412",
                "pickup_address": "Howrah Railway Station",
                "dropoff_address": "Park Street, Kolkata",
                "distance_km": 5.4,
                "fare_amount": 145.0,
                "payment_mode": "Cash",
                "status": "COMPLETED",
                "completed_at": "Today, 11:20 AM"
            },
            {
                "trip_id": "trip-hist-2",
                "booking_id": "book-hist-2",
                "passenger_name": "Sonia Ghosh",
                "passenger_phone": "+91 98111 22334",
                "driver_id": "drv-002",
                "driver_name": "Priya Sharma",
                "cab_type": "Blu",
                "vehicle_number": "WB-06-EV-9021",
                "pickup_address": "Salt Lake Sector V (Tech Hub)",
                "dropoff_address": "Netaji Subhash Chandra Bose Int. Airport (CCU)",
                "distance_km": 12.8,
                "fare_amount": 320.0,
                "payment_mode": "Cash",
                "status": "COMPLETED",
                "completed_at": "Today, 01:15 PM"
            }
        ]

    def create_booking(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        booking_id = f"bk-{str(uuid.uuid4())[:8]}"
        pickup_addr = user_data.get("pickup_address", "Howrah Railway Station")
        dropoff_addr = user_data.get("dropoff_address", "Park Street, Kolkata")
        cab_type = user_data.get("cab_type", "Classic")

        # Resolve coords
        pickup_coords = LANDMARKS.get(pickup_addr, DEFAULT_CENTER)
        dropoff_coords = LANDMARKS.get(dropoff_addr, [DEFAULT_CENTER[0] + 0.03, DEFAULT_CENTER[1] + 0.02])

        dist_km = calculate_distance_km(pickup_coords, dropoff_coords)
        if dist_km < 1.0:
            dist_km = 3.5

        # Base pricing
        rates = {"Classic": (40, 14), "Blu": (50, 16), "Deluxe": (80, 22)}
        base, per_km = rates.get(cab_type, (40, 14))
        fare = round(base + (dist_km * per_km), 2)

        booking = {
            "booking_id": booking_id,
            "user_name": user_data.get("user_name", "Anonymous Passenger"),
            "user_email": user_data.get("user_email", "passenger@namastetaxis.com"),
            "user_phone": user_data.get("user_phone", "+91 99999 88888"),
            "pickup_address": pickup_addr,
            "dropoff_address": dropoff_addr,
            "pickup_coords": pickup_coords,
            "dropoff_coords": dropoff_coords,
            "cab_type": cab_type,
            "estimated_distance_km": dist_km,
            "estimated_fare": fare,
            "payment_mode": "Cash only",
            "status": "REQUESTED",
            "assigned_driver_id": None,
            "created_at": datetime.now().strftime("%I:%M %p")
        }
        self.bookings[booking_id] = booking
        return booking

    def assign_driver(self, booking_id: str, driver_id: str) -> Optional[Dict[str, Any]]:
        booking = self.bookings.get(booking_id)
        driver = self.drivers.get(driver_id)
        if not booking or not driver:
            return None

        trip_id = f"trp-{str(uuid.uuid4())[:8]}"
        
        # Calculate waypoints for route
        waypoints = generate_route_waypoints(booking["pickup_coords"], booking["dropoff_coords"], steps=18)

        trip = {
            "trip_id": trip_id,
            "booking_id": booking_id,
            "driver_id": driver_id,
            "driver_name": driver["name"],
            "driver_phone": driver["phone"],
            "cab_type": driver["cab_type"],
            "vehicle_model": driver["vehicle_model"],
            "vehicle_number": driver["vehicle_number"],
            "driver_rating": driver["rating"],
            "passenger_name": booking["user_name"],
            "passenger_phone": booking["user_phone"],
            "pickup_address": booking["pickup_address"],
            "dropoff_address": booking["dropoff_address"],
            "pickup_coords": booking["pickup_coords"],
            "dropoff_coords": booking["dropoff_coords"],
            "distance_km": booking["estimated_distance_km"],
            "fare_amount": booking["estimated_fare"],
            "payment_mode": "Cash",
            "status": "ASSIGNED", # ASSIGNED -> ACCEPTED -> IN_PROGRESS -> COMPLETED
            "waypoints": waypoints,
            "current_step": 0,
            "current_coords": driver["coords"],
            "start_time": None,
            "end_time": None
        }

        # Update driver and booking state
        driver["status"] = "On Trip"
        driver["current_trip_id"] = trip_id
        booking["status"] = "ASSIGNED"
        booking["assigned_driver_id"] = driver_id
        booking["trip_id"] = trip_id

        self.trips[trip_id] = trip
        return trip

    def driver_accept_trip(self, trip_id: str) -> Optional[Dict[str, Any]]:
        trip = self.trips.get(trip_id)
        if not trip:
            return None
        trip["status"] = "ACCEPTED"
        booking = self.bookings.get(trip["booking_id"])
        if booking:
            booking["status"] = "DRIVER_ACCEPTED"
        return trip

    def driver_start_trip(self, trip_id: str) -> Optional[Dict[str, Any]]:
        trip = self.trips.get(trip_id)
        if not trip:
            return None
        trip["status"] = "IN_PROGRESS"
        trip["start_time"] = datetime.now().isoformat()
        booking = self.bookings.get(trip["booking_id"])
        if booking:
            booking["status"] = "IN_PROGRESS"
        return trip

    def update_trip_progress(self, trip_id: str, step_index: int) -> Optional[Dict[str, Any]]:
        trip = self.trips.get(trip_id)
        if not trip or trip["status"] != "IN_PROGRESS":
            return None
        
        waypoints = trip["waypoints"]
        if 0 <= step_index < len(waypoints):
            trip["current_step"] = step_index
            trip["current_coords"] = waypoints[step_index]
            # Update driver's coordinates as well
            driver = self.drivers.get(trip["driver_id"])
            if driver:
                driver["coords"] = waypoints[step_index]
        return trip

    def driver_end_trip(self, trip_id: str) -> Optional[Dict[str, Any]]:
        trip = self.trips.get(trip_id)
        if not trip:
            return None

        trip["status"] = "COMPLETED"
        trip["end_time"] = datetime.now().isoformat()
        
        driver = self.drivers.get(trip["driver_id"])
        if driver:
            driver["status"] = "Available"
            driver["current_trip_id"] = None
            if trip["waypoints"]:
                driver["coords"] = trip["waypoints"][-1]

        booking = self.bookings.get(trip["booking_id"])
        if booking:
            booking["status"] = "COMPLETED"

        # Record into Trip History
        history_record = {
            "trip_id": trip["trip_id"],
            "booking_id": trip["booking_id"],
            "passenger_name": trip["passenger_name"],
            "passenger_phone": trip["passenger_phone"],
            "driver_id": trip["driver_id"],
            "driver_name": trip["driver_name"],
            "cab_type": trip["cab_type"],
            "vehicle_number": trip["vehicle_number"],
            "pickup_address": trip["pickup_address"],
            "dropoff_address": trip["dropoff_address"],
            "distance_km": trip["distance_km"],
            "fare_amount": trip["fare_amount"],
            "payment_mode": "Cash",
            "status": "COMPLETED",
            "completed_at": datetime.now().strftime("%I:%M %p")
        }
        self.trip_history.insert(0, history_record)

        # Stream into Google Cloud BigQuery
        bigquery_pipeline.stream_ride_to_bigquery(history_record)

        return trip

    def reset_state(self):
        """Resets simulation back to clean start."""
        self.bookings.clear()
        self.trips.clear()
        self._initialize_default_fleet()
        return {"status": "RESET_COMPLETED"}

# Global State Instance
state = RideStateManager()
