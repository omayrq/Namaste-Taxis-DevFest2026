import os
import math
from typing import List, Tuple, Dict, Any

GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY", "")

# Default coordinates: Kolkata (matching the problem statement's context / DevFest)
DEFAULT_CENTER = [22.5726, 88.3639]

# Predefined key landmarks for seamless demo & address suggestions
LANDMARKS = {
    "Howrah Railway Station": [22.5852, 88.3426],
    "Park Street, Kolkata": [22.5519, 88.3524],
    "Salt Lake Sector V (Tech Hub)": [22.5735, 88.4331],
    "Victoria Memorial": [22.5448, 88.3426],
    "Netaji Subhash Chandra Bose Int. Airport (CCU)": [22.6547, 88.4467],
    "Eden Gardens Stadium": [22.5646, 88.3433],
    "New Town Ecospace Business Park": [22.5965, 88.4721],
    "South City Mall, Prince Anwar Shah Rd": [22.5015, 88.3615]
}

def calculate_distance_km(coord1: List[float], coord2: List[float]) -> float:
    """
    Haversine formula to compute great-circle distance in kilometers.
    """
    lat1, lon1 = coord1[0], coord1[1]
    lat2, lon2 = coord2[0], coord2[1]

    R = 6371.0 # Earth radius in km
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
         math.sin(dlon / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return round(R * c, 2)

def generate_route_waypoints(start: List[float], end: List[float], steps: int = 15) -> List[List[float]]:
    """
    Generates intermediate coordinates along a path with realistic slight road curves
    for smooth real-time driver movement animation.
    """
    waypoints = []
    lat1, lon1 = start[0], start[1]
    lat2, lon2 = end[0], end[1]

    for i in range(steps + 1):
        ratio = i / float(steps)
        # S-curve interpolation with slight road wobble
        lat = lat1 + (lat2 - lat1) * ratio
        lon = lon1 + (lon2 - lon1) * ratio
        # Slight sinusoidal curvature to look like roads
        wobble = math.sin(ratio * math.pi) * 0.0025
        waypoints.append([round(lat + wobble, 6), round(lon - wobble * 0.5, 6)])

    return waypoints
