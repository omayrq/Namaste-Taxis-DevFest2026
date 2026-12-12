# 🚕 Namaste Taxis — Real-Time Mobility & Smart Dispatch Platform
### Google DevFest 2026 "Vibe Coding" Hackathon | Problem Statement #9 Solution
**Built exclusively using Google Technologies & Cloud Ecosystem**  
**Developer:** Omayr ([@omayrq](https://github.com/omayrq)) | **Version:** `v2.0.0-DevFest2026`

---

## 🌟 Executive Summary & Hackathon Context

This project transforms and elevates the **Uber Real-Time Data Engineering** repository into a full-scale, connected 3-tier mobility ecosystem built for **Google DevFest 2026**.

It addresses all explicit specifications from **Problem Statement #9 (Namaste Taxis)** from the DevFest problem matrix, with end-to-end synchronization across:
1. **Android 1 Specification:** Passenger Web/Mobile App (GPS map, cab selection, booking).
2. **Android 2 Specification:** Driver Companion App (Status toggle, trip navigation, distance odometer, **Cash Only** fare collection).
3. **Full-Stack Admin Specification:** Central Dispatch Command Center (Live radar map, Google Gemini AI Smart Dispatch, trip history with user/driver filters).
4. **Google Cloud Analytical Data Warehouse:** Upgraded from legacy Azure Event Hubs to **Google Cloud BigQuery & Pub/Sub streaming architecture**.

---

## 🏛️ Architecture: Built Exclusively on Google Technologies

```
                                  ┌───────────────────────────────────────────────┐
                                  │           Google Maps Platform                │
                                  │   (Maps JS, Directions, Advanced Markers)     │
                                  └───────────────────────┬───────────────────────┘
                                                          │
   ┌─────────────────────────┐                            │                            ┌─────────────────────────┐
   │     PASSENGER APP       │◄───────────────────────────┼───────────────────────────►│       DRIVER APP        │
   │ (/user)                 │                            │                            │ (/driver)               │
   │ - Splash Screen         │                    Real-Time Sync                       │ - Splash Screen         │
   │ - Google/Phone Login    │               (FastAPI WebSockets /                     │ - Driver Login          │
   │ - Classic / Blu / Deluxe│                  Cloud Firestore)                       │ - Available / Offline   │
   │ - Live GPS Route        │                            │                            │ - Start / End Trip      │
   │ - Fare Receipt          │                            │                            │ - Odometer Distance     │
   └────────────┬────────────┘                            │                            │ - Cash Only Payment     │
                │                                         │                            └────────────▲────────────┘
                │ Booking Request                         ▼                                         │
                └──────────────────────────►┌───────────────────────────┐                           │ Dispatched Trip
                                            │   ADMIN DISPATCH CENTER   │───────────────────────────┘
                                            │ (/admin)                  │
                                            │ - Live Fleet Radar Map    │
                                            │ - Gemini AI Smart Match   │
                                            │ - Trip History & Filters  │
                                            └─────────────┬─────────────┘
                                                          │
                                         Real-Time Stream │ Ingestion
                                                          ▼
                                            ┌───────────────────────────┐
                                            │   Google Cloud BigQuery   │
                                            │   (fact_trips dataset)    │
                                            │ - Revenue Analytics       │
                                            │ - Driver Utilization      │
                                            └───────────────────────────┘
```

---

## 📱 Problem Statement Requirements Matrix

| Requirement from DevFest Specification | Solution Implementation | Status |
|---|---|:---:|
| **Android 1: User Splash Screen** | Displays logo, version `v2.0.0-DevFest`, developer info `Omayr (@omayrq)` | ✅ Complete |
| **Android 1: User Login/Registration** | Name, email, mobile number + Google Sign-In button | ✅ Complete |
| **Android 1: Home Map with GPS** | Live interactive Google-styled map pointed to user location with car markers | ✅ Complete |
| **Android 1: 3 Types of Cabs** | **Classic** (Daily), **Blu** (100% Electric), and **Deluxe** (Premium Executive) | ✅ Complete |
| **Android 1: View nearby cabs on map** | Live rotating vehicle markers displaying available cabs nearby | ✅ Complete |
| **Android 1: From & To Location** | GPS / Landmark selection + custom address input | ✅ Complete |
| **Android 1: Book Cab** | Submits booking request directly to Admin dashboard in real time | ✅ Complete |
| **Android 2: Driver Splash Screen** | Displays logo, version, developer details | ✅ Complete |
| **Android 2: Driver Login Only** | Login with username and password (pre-configured driver profiles) | ✅ Complete |
| **Android 2: Status Toggle** | `Available` / `Not available` status broadcasted to Admin radar | ✅ Complete |
| **Android 2: View Assigned Trip** | Passenger name, phone, pickup, destination, estimated fare | ✅ Complete |
| **Android 2: Start Trip & End Trip** | Step-by-step action buttons with active trip buzzer | ✅ Complete |
| **Android 2: Distance Tracking** | Real-time GPS distance odometer advancing dynamically along route | ✅ Complete |
| **Android 2: Show Amount to be Paid** | **Cash Only** fare invoice modal upon trip completion | ✅ Complete |
| **Admin: Login** | Secure admin login | ✅ Complete |
| **Admin: Book Cab Request List** | Real-time list of all incoming passenger requests | ✅ Complete |
| **Admin: View nearby drivers & assign** | Interactive radar map + list view with manual & AI assignment | ✅ Complete |
| **Admin: Notify Driver & Passenger** | Instant two-way WebSocket push notifications to all apps | ✅ Complete |
| **Admin: Trip History with Filters** | Comprehensive history table with instant filtering by **User** and **Driver** | ✅ Complete |
| **Integration: Should all work In Sync** | Real-time WebSocket event bus + **Multi-Screen Pitch Studio** (`/`) | ✅ Complete |

---

## 🚀 Google Technologies Integrated

1. **Google Gemini AI 1.5 Flash (`google_services/gemini_ai.py`):**
   - **AI Smart Dispatcher:** Evaluates proximity, driver rating, vehicle tier compatibility, and traffic to recommend the optimal driver with AI reasoning.
   - **AI Traffic & Fare Advisor:** Analyzes route distance, predicts congestion, and generates natural language trip insights.
2. **Google Maps Platform (`google_services/maps_config.py`):**
   - Interactive styled mapping with route waypoints, landmark geocoding, and vehicle pins.
3. **Google Cloud BigQuery Pipeline (`google_services/bigquery_pipeline.py`):**
   - Direct streaming ingestion of completed rides into BigQuery analytical table schema (`devfest-2026-namaste-taxis.namaste_taxis_dw.fact_trips`).
   - Real-time SQL aggregation metrics (Total Revenue, Trips Streamed, Fleet breakdown).
4. **Firebase / Google Cloud Firestore Protocol:**
   - Real-time state broadcasting enabling instant cross-screen synchronization.

---

## ⚡ Quick Start & Live Pitch Demo

### 1. Installation
```bash
git clone https://github.com/omayrq/Uber_Data_Engineer_Project.git
cd Uber_Data_Engineer_Project
pip install -r requirements.txt
```

### 2. Configure Environment (Optional)
```bash
cp .env.example .env
# Add your Google API Keys if available (App works seamlessly with built-in fallbacks if omitted):
# GOOGLE_MAPS_API_KEY=your_key
# GEMINI_API_KEY=your_key
```

### 3. Launch Server
```bash
python api.py
```
Server runs at **`http://localhost:8000`**.

---

## 🎬 How to Present to DevFest Judges

Open **`http://localhost:8000`** to access the **Live Multi-Screen Pitch Studio**:

* **Left Screen:** Passenger App (Mockup of Android 1)
* **Middle Screen:** Admin Dispatch & BigQuery Console
* **Right Screen:** Driver App (Mockup of Android 2)

### The 10-Second Winning Pitch:
Click the **"⚡ 1-Click Auto Demo"** button at the top:
1. Passenger automatically books a **Blu (Electric)** cab.
2. Admin Console instantly detects the request on radar.
3. **Google Gemini AI Smart Dispatch** selects the best driver with live reasoning.
4. Driver App alerts the driver with buzzer; Driver accepts and starts the trip.
5. Car moves in real time along the map while the distance odometer advances.
6. Driver ends trip, generating a **Cash Only** invoice, and trip data streams live into **Google Cloud BigQuery**!

You can also open any screen individually:
* **Passenger App:** [http://localhost:8000/user](http://localhost:8000/user)
* **Driver Partner:** [http://localhost:8000/driver](http://localhost:8000/driver)
* **Admin Dispatch:** [http://localhost:8000/admin](http://localhost:8000/admin)

---

## 🧪 Verification & Automated Testing

To run the end-to-end automated test suite verifying all 9 problem statement requirements:
```bash
python test_e2e.py
```

All 7 test suites pass with `200 OK`.

---

## 📄 License
Apache-2.0 • Built with passion for **Google DevFest 2026**.
