import os
import json
import asyncio
import logging
from typing import List, Dict, Any, Optional

from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from state_manager import state
from google_services.gemini_ai import ai_smart_dispatch, ai_fare_and_traffic_insight
from google_services.bigquery_pipeline import bigquery_pipeline
from google_services.maps_config import LANDMARKS, DEFAULT_CENTER

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("namaste_taxis")

app = FastAPI(
    title="Namaste Taxis - Google DevFest 2026",
    description="Real-Time Unified Ride Hailing Ecosystem built with Google Cloud, Google Maps Platform, Google Gemini AI & BigQuery.",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure directories exist
os.makedirs("templates", exist_ok=True)
os.makedirs("static", exist_ok=True)
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

# -------------------------------------------------------------
# Real-Time WebSocket Connection Manager
# -------------------------------------------------------------
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"WebSocket client connected. Active: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            logger.info(f"WebSocket client disconnected. Active: {len(self.active_connections)}")

    async def broadcast(self, message: Dict[str, Any]):
        dead = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                dead.append(connection)
        for d in dead:
            self.disconnect(d)

manager = ConnectionManager()

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        # Send initial sync payload
        await websocket.send_json({
            "type": "INITIAL_SYNC",
            "drivers": list(state.drivers.values()),
            "bookings": list(state.bookings.values()),
            "trips": list(state.trips.values()),
            "history": state.trip_history
        })
        while True:
            data = await websocket.receive_text()
            try:
                parsed = json.loads(data)
                # Handle client ping or direct event relay
                if parsed.get("type") == "PING":
                    await websocket.send_json({"type": "PONG"})
            except Exception:
                pass
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.warning(f"WebSocket error: {e}")
        manager.disconnect(websocket)

# -------------------------------------------------------------
# Frontend Page Routes
# -------------------------------------------------------------
@app.get("/", response_class=HTMLResponse)
@app.get("/demo", response_class=HTMLResponse)
def pitch_studio_page(request: Request):
    """Unified Triple-Screen Hackathon Pitch Studio (Passenger, Driver & Admin)."""
    return templates.TemplateResponse(
        request=request,
        name="pitch_studio.html",
        context={
            "landmarks": list(LANDMARKS.keys()),
            "drivers": list(state.drivers.values()),
            "google_maps_key": os.getenv("GOOGLE_MAPS_API_KEY", "")
        }
    )

@app.get("/user", response_class=HTMLResponse)
def user_app_page(request: Request):
    """Standalone Passenger Web App."""
    return templates.TemplateResponse(
        request=request,
        name="user.html",
        context={
            "landmarks": list(LANDMARKS.keys()),
            "google_maps_key": os.getenv("GOOGLE_MAPS_API_KEY", "")
        }
    )

@app.get("/driver", response_class=HTMLResponse)
def driver_app_page(request: Request):
    """Standalone Driver Companion App."""
    return templates.TemplateResponse(
        request=request,
        name="driver.html",
        context={
            "drivers": list(state.drivers.values()),
            "google_maps_key": os.getenv("GOOGLE_MAPS_API_KEY", "")
        }
    )

@app.get("/admin", response_class=HTMLResponse)
def admin_panel_page(request: Request):
    """Standalone Admin Command & Dispatch Center."""
    return templates.TemplateResponse(
        request=request,
        name="admin.html",
        context={
            "drivers": list(state.drivers.values()),
            "google_maps_key": os.getenv("GOOGLE_MAPS_API_KEY", "")
        }
    )

# -------------------------------------------------------------
# REST API Models & Endpoints
# -------------------------------------------------------------
class BookingRequest(BaseModel):
    user_name: str
    user_phone: str
    user_email: Optional[str] = "passenger@namastetaxis.com"
    pickup_address: str
    dropoff_address: str
    cab_type: str = "Classic" # Classic, Blu, Deluxe

class AssignRequest(BaseModel):
    driver_id: str

class StatusUpdateRequest(BaseModel):
    status: str # Available or Not available

class FareEstimateRequest(BaseModel):
    pickup_address: str
    dropoff_address: str
    cab_type: str = "Classic"

@app.get("/api/state")
def get_full_state():
    return {
        "drivers": list(state.drivers.values()),
        "bookings": list(state.bookings.values()),
        "trips": list(state.trips.values()),
        "history": state.trip_history,
        "landmarks": LANDMARKS
    }

@app.get("/api/drivers")
def get_drivers():
    return list(state.drivers.values())

@app.post("/api/drivers/{driver_id}/status")
async def update_driver_status(driver_id: str, payload: StatusUpdateRequest):
    driver = state.drivers.get(driver_id)
    if not driver:
        raise HTTPException(status_code=404, detail="Driver not found")
    driver["status"] = payload.status
    await manager.broadcast({
        "type": "DRIVER_STATUS_CHANGED",
        "driver_id": driver_id,
        "status": payload.status,
        "driver": driver
    })
    return driver

@app.post("/api/bookings")
async def create_booking(payload: BookingRequest):
    booking = state.create_booking(payload.dict())
    await manager.broadcast({
        "type": "NEW_BOOKING_REQUEST",
        "booking": booking
    })
    return booking

@app.get("/api/bookings")
def get_bookings():
    return list(state.bookings.values())

@app.post("/api/bookings/{booking_id}/assign")
async def assign_driver(booking_id: str, payload: AssignRequest):
    trip = state.assign_driver(booking_id, payload.driver_id)
    if not trip:
        raise HTTPException(status_code=400, detail="Unable to assign driver")
    
    await manager.broadcast({
        "type": "DRIVER_ASSIGNED",
        "trip": trip,
        "booking": state.bookings[booking_id],
        "driver": state.drivers[payload.driver_id]
    })
    return trip

@app.post("/api/ai/dispatch/{booking_id}")
async def ai_smart_dispatch_endpoint(booking_id: str):
    """Google Gemini AI Auto-Dispatch Endpoint"""
    booking = state.bookings.get(booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking request not found")

    available_drivers = [d for d in state.drivers.values() if d["status"] == "Available"]
    if not available_drivers:
        return {"status": "NO_DRIVERS", "message": "No drivers currently available for dispatch."}

    match_result = ai_smart_dispatch(booking, available_drivers)
    matched_driver_id = match_result.get("matched_driver_id")

    if matched_driver_id:
        trip = state.assign_driver(booking_id, matched_driver_id)
        if trip:
            await manager.broadcast({
                "type": "AI_DISPATCH_COMPLETED",
                "trip": trip,
                "booking": state.bookings[booking_id],
                "driver": state.drivers[matched_driver_id],
                "ai_reasoning": match_result.get("reasoning"),
                "provider": match_result.get("provider")
            })
            return {
                "status": "ASSIGNED",
                "trip": trip,
                "ai_details": match_result
            }

    return {"status": "FAILED", "reason": match_result.get("reasoning")}

@app.post("/api/ai/fare-estimate")
def fare_estimate(payload: FareEstimateRequest):
    pickup_coords = LANDMARKS.get(payload.pickup_address, DEFAULT_CENTER)
    dropoff_coords = LANDMARKS.get(payload.dropoff_address, [DEFAULT_CENTER[0] + 0.03, DEFAULT_CENTER[1] + 0.02])
    
    from google_services.maps_config import calculate_distance_km
    dist = calculate_distance_km(pickup_coords, dropoff_coords)
    if dist < 1.0: dist = 3.5

    result = ai_fare_and_traffic_insight(
        payload.pickup_address, payload.dropoff_address, payload.cab_type, dist
    )
    result["distance_km"] = dist
    return result

@app.post("/api/trips/{trip_id}/accept")
async def accept_trip(trip_id: str):
    trip = state.driver_accept_trip(trip_id)
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    await manager.broadcast({
        "type": "TRIP_ACCEPTED",
        "trip": trip
    })
    return trip

@app.post("/api/trips/{trip_id}/start")
async def start_trip(trip_id: str):
    trip = state.driver_start_trip(trip_id)
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    await manager.broadcast({
        "type": "TRIP_STARTED",
        "trip": trip
    })
    return trip

@app.post("/api/trips/{trip_id}/step")
async def update_trip_step(trip_id: str, step: int):
    trip = state.update_trip_progress(trip_id, step)
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    await manager.broadcast({
        "type": "TRIP_PROGRESS",
        "trip_id": trip_id,
        "step": step,
        "coords": trip["current_coords"]
    })
    return {"status": "OK", "coords": trip["current_coords"]}

@app.post("/api/trips/{trip_id}/end")
async def end_trip(trip_id: str):
    trip = state.driver_end_trip(trip_id)
    if not trip:
        raise HTTPException(status_code=404, detail="Trip not found")
    
    await manager.broadcast({
        "type": "TRIP_COMPLETED",
        "trip": trip,
        "cash_fare_inr": trip["fare_amount"],
        "analytics": bigquery_pipeline.get_realtime_analytics()
    })
    return trip

@app.get("/api/history")
def get_trip_history(user: Optional[str] = None, driver: Optional[str] = None):
    records = state.trip_history
    if user:
        records = [r for r in records if user.lower() in r.get("passenger_name", "").lower()]
    if driver:
        records = [r for r in records if driver.lower() in r.get("driver_name", "").lower()]
    return records

@app.get("/api/analytics/bigquery")
def get_bigquery_analytics():
    return bigquery_pipeline.get_realtime_analytics()

@app.post("/api/simulation/reset")
async def reset_simulation():
    res = state.reset_state()
    await manager.broadcast({
        "type": "SIMULATION_RESET",
        "drivers": list(state.drivers.values()),
        "bookings": [],
        "trips": []
    })
    return res

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)
