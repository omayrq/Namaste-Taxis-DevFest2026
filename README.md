# 🚕 Namaste Taxis — Real-Time Mobility & Smart Dispatch Ecosystem
### Google DevFest 2026 "Vibe Coding" Hackathon | Problem Statement #9 Solution
**Built 100% using Google Cloud, Google Maps Platform & Gemini AI**  
**Developer:** Omayr Qureshi ([@omayrq](https://github.com/omayrq)) | **Version:** `v2.0.0-DevFest2026`

[![Google Cloud Run](https://img.shields.io/badge/Google_Cloud_Run-Live_Production-4285F4?logo=googlecloud&logoColor=white)](https://namaste-taxis-64945607038.us-central1.run.app/)
[![Google Gemini 1.5 Flash](https://img.shields.io/badge/Google_Gemini-1.5_Flash_AI-8E75C2?logo=googlegemini&logoColor=white)](https://ai.google.dev/)
[![Google Maps](https://img.shields.io/badge/Google_Maps-Platform_API-34A853?logo=googlemaps&logoColor=white)](https://developers.google.com/maps)
[![Google BigQuery](https://img.shields.io/badge/Google_BigQuery-Streaming_Pipeline-EA4335?logo=googlecloud&logoColor=white)](https://cloud.google.com/bigquery)
[![DevFest 2026](https://img.shields.io/badge/DevFest_2026-Problem_%239_Namaste_Taxis-FF6D00)](https://github.com/omayrq/Namaste-Taxis-DevFest2026)

---

## 🌐 Live Production Deployment on Google Cloud Run

The complete ecosystem is deployed live and continuously served via **Google Cloud Run**:

| Application / View | Live Public HTTPS URL | Description |
| :--- | :--- | :--- |
| ⚡ **Multi-Screen Pitch Studio** | **[Launch Studio ↗](https://namaste-taxis-64945607038.us-central1.run.app/)** | **Recommended for Judges:** Displays Passenger, Driver, and Admin side-by-side with a 1-Click Auto Demo. |
| 📱 **Passenger App** | **[Open Passenger App ↗](https://namaste-taxis-64945607038.us-central1.run.app/user)** | Android 1 Spec: Splash screen, GPS map, cab tiers (Classic/Blu/Deluxe), and booking. |
| 🚖 **Driver Companion App** | **[Open Driver App ↗](https://namaste-taxis-64945607038.us-central1.run.app/driver)** | Android 2 Spec: Available toggle, real-time trip HUD, GPS odometer, and **Cash Only** receipt. |
| 🖥️ **Admin Command Center** | **[Open Admin Console ↗](https://namaste-taxis-64945607038.us-central1.run.app/admin)** | Admin Spec: Fleet radar, Gemini AI Auto-Dispatch, driver assignment, and User/Driver history filters. |
| 📊 **BigQuery Stream Telemetry** | **[View BigQuery JSON ↗](https://namaste-taxis-64945607038.us-central1.run.app/api/analytics/bigquery)** | Live analytical metrics streamed from completed rides. |

---

## 🌟 Executive Summary & Hackathon Context

This project addresses **Problem Statement #9: Namaste Taxis** from the **Google DevFest 2026 Hackathon**.

The challenge requires engineering a synchronized, real-time 3-actor fleet mobility ecosystem:
1. **Passenger App (Android 1)**: Interactive map, nearby cab markers, tier selection (`Classic`, `Blu`, `Deluxe`), and trip request dispatch.
2. **Driver App (Android 2)**: Availability status toggle (`Available` / `Not Available`), real-time navigation, trip distance tracking, and payment collection (**Cash Only**).
3. **Admin Panel**: Real-time fleet radar, driver assignment, notification push, and comprehensive trip history filterable by User and Driver.
4. **Google Cloud Analytical Data Warehouse**: Streaming trip ingestion into **Google Cloud BigQuery** for real-time fleet analytics and revenue tracking.
5. **Google Gemini AI Integration**: Autonomous smart dispatch engine that evaluates traffic, ratings, vehicle tier matching, and distance with natural language reasoning.

---

## 🏛️ System Architecture

```
                                  ┌───────────────────────────────────────────────┐
                                  │           Google Maps Platform                │
                                  │   (Maps JS, Directions, Advanced Markers)     │
                                  └───────────────────────┬───────────────────────┘
                                                          │
   ┌─────────────────────────┐                            │                            ┌─────────────────────────┐
   │     PASSENGER APP       │◄───────────────────────────┼───────────────────────────►│       DRIVER APP        │
   │ (/user)                 │                            │                            │ (/driver)               │
   │ - Splash Screen (Omayr) │                    Real-Time Sync                       │ - Splash Screen         │
   │ - Google Auth           │               (FastAPI WebSockets /                     │ - Driver Login          │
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

## 📱 Problem Statement #9 Compliance Matrix

| Requirement from DevFest Specification | Solution Implementation | Status |
|---|---|:---:|
| **Android 1: User Splash Screen** | Displays logo, version `v2.0.0-DevFest`, developer info `Omayr (@omayrq)` | ✅ Complete |
| **Android 1: User Login/Registration** | Name, email, mobile number + Google Sign-In button | ✅ Complete |
| **Android 1: Home Map with GPS** | Live interactive Google-styled map pointed to user location with vehicle markers | ✅ Complete |
| **Android 1: 3 Types of Cabs** | **Classic** (Daily), **Blu** (100% Electric), and **Deluxe** (Premium Executive) | ✅ Complete |
| **Android 1: View nearby cabs on map** | Live rotating vehicle markers displaying available cabs nearby in real-time | ✅ Complete |
| **Android 1: From & To Location** | GPS / Landmark selection + custom address input | ✅ Complete |
| **Android 1: Book Cab** | Submits booking request directly to Admin dashboard via WebSocket | ✅ Complete |
| **Android 2: Driver Splash Screen** | Displays logo, version, developer details | ✅ Complete |
| **Android 2: Driver Login Only** | Login with credentials (pre-configured driver profiles) | ✅ Complete |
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
| **Integration: Should all work In Sync** | Real-time event bus + **Multi-Screen Pitch Studio** (`/`) | ✅ Complete |

---

## 🚀 Google Technologies Integrated

1. **Google Cloud Run (`Dockerfile`)**:
   - Containerized deployment hosted on Google Cloud serverless container infrastructure with auto-scaling and WebSocket streaming support.
2. **Google Gemini 1.5 Flash (`google_services/gemini_ai.py`)**:
   - **AI Smart Dispatcher:** Evaluates proximity, driver rating, vehicle tier compatibility, and traffic to recommend the optimal driver with AI reasoning.
   - **AI Traffic & Fare Advisor:** Analyzes route distance, predicts congestion, and generates natural language trip insights.
3. **Google Maps Platform (`google_services/maps_config.py`)**:
   - Google Vector Maps integration, landmark geocoding, and smooth simulated GPS car animation.
4. **Google Cloud BigQuery Pipeline (`google_services/bigquery_pipeline.py`)**:
   - Direct streaming ingestion of completed rides into BigQuery analytical table schema (`devfest-2026-namaste-taxis.namaste_taxis_dw.fact_trips`).
   - Real-time SQL aggregation metrics (Total Revenue, Trips Streamed, Fleet breakdown).
5. **Google Cloud Build (`cloudbuild.yaml`)**:
   - Automated CI/CD pipeline building Docker images and publishing revisions to Google Artifact Registry and Cloud Run.

---

## 🎬 How to Present to DevFest Judges

Open **[https://namaste-taxis-64945607038.us-central1.run.app/](https://namaste-taxis-64945607038.us-central1.run.app/)** to access the **Live Multi-Screen Pitch Studio**:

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

---

## 💻 Local Development Setup

### 1. Clone the Repository
```bash
git clone https://github.com/omayrq/Namaste-Taxis-DevFest2026.git
cd Namaste-Taxis-DevFest2026
pip install -r requirements.txt
```

### 2. Run Locally
```bash
uvicorn api:app --host 127.0.0.1 --port 8000 --reload
```
Open **`http://localhost:8000`** in your browser.

### 3. Run Automated Verification Tests
```bash
python test_e2e.py
```
*(All 7 test phases pass with `200 OK`)*.

---

## 📄 License
Apache-2.0 • Built with passion for **Google DevFest 2026**.
