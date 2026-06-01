# Health Prediction Application

![React](https://img.shields.io/badge/React-18-61DAFB?logo=react)
![Flask](https://img.shields.io/badge/Flask-3-000000?logo=flask)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?logo=sqlite)


> 🚀 Full-stack AI-powered health analytics system with real-time prediction, REST API, and scalable architecture

A full-stack web application for managing patient health records and generating **AI-powered health assessments** from blood test vitals. Built with a modern React frontend and a production-oriented Flask REST API, it demonstrates end-to-end software engineering: CRUD operations, validation, persistent storage, and intelligent prediction with cloud AI and local fallback.

> **Disclaimer:** This project is for **educational and portfolio purposes only**. It is not a medical device and does not provide clinical diagnosis or treatment advice.

---

## Overview

**Health Prediction Application** helps users store patient profiles (name, contact, date of birth) and key lab values—**glucose**, **haemoglobin**, and **cholesterol**. On save, the backend analyzes vitals using the **Hugging Face Inference API** (with a rule-based fallback) and auto-generates concise medical-style remarks stored with each record.

Ideal for showcasing full-stack skills to recruiters: clean architecture, REST design, React hooks, and third-party API integration.

---


## Tech Stack

| Layer | Technology |
|-------|------------|
| **Frontend** | React 18, Vite, React Router |
| **UI** | Bootstrap 5, Bootstrap Icons |
| **HTTP Client** | Axios |
| **Backend** | Python, Flask 3 |
| **ORM / Database** | SQLAlchemy, SQLite |
| **AI** | Hugging Face Inference API |
| **Validation** | Client-side + server-side (email-validator) |
| **Deployment-ready** | Gunicorn (WSGI), environment-based config |

---

## Features

- **CRUD operations** — Create, read, update, and delete patient records via REST API and UI
- **AI health prediction** — Hugging Face–powered brief assessments; local rule engine fallback if API fails
- **Data validation** — Field-level errors for email, dates, and numeric vital ranges
- **REST API** — JSON responses, consistent error envelopes, CORS support
- **SQLite storage** — Lightweight relational persistence with SQLAlchemy models
- **Dashboard** — Stat cards, searchable paginated table, responsive layout
- **Toast notifications** — Success and error feedback on all mutations
- **Auto-refresh** — Patient table reloads after create, update, or delete

---


## System Architecture

```
┌──────────────────────────────────────────────────────────────┐
│  React Frontend (localhost:3000)                              │
│  Bootstrap · Axios · Custom Hooks · Toast · Form Validation   │
└────────────────────────────┬─────────────────────────────────┘
                             │ REST / JSON
                             ▼
┌──────────────────────────────────────────────────────────────┐
│  Flask API (localhost:5000)                                   │
│  Blueprints · Validators · Error Handlers · CORS              │
└────────────┬─────────────────────────────┬───────────────────┘
             │                             │
             ▼                             ▼
┌────────────────────────┐   ┌────────────────────────────────┐
│  SQLite + SQLAlchemy    │   │  Prediction Pipeline            │
│  patients table         │   │  Hugging Face API → fallback    │
└────────────────────────┘   └────────────────────────────────┘
```

### Frontend layers

```
pages/  →  hooks/  →  services/  →  api.js (Axios)  →  Flask
```

### Project structure

```
health_prediction/
├── README.md
├── .gitignore
├── backend/
│   ├── run.py                 # Development server
│   ├── wsgi.py                # Production entry (Gunicorn)
│   ├── requirements.txt
│   ├── .env.example
│   └── app/
│       ├── api/               # patients, prediction routes
│       ├── models/            # Patient SQLAlchemy model
│       ├── services/          # prediction_service, huggingface_service
│       ├── validators.py
│       └── config.py
└── frontend/
    ├── package.json
    ├── vite.config.js
    └── src/
        ├── pages/             # Dashboard, AddPatient, EditPatient
        ├── hooks/             # usePatients, usePatient
        ├── services/          # patientService, api.js
        └── components/
```

---

## Database Schema

**Table: `patients`**

| Column | Type | Notes |
|--------|------|--------|
| `id` | INTEGER | Primary key |
| `full_name` | VARCHAR(120) | Required |
| `date_of_birth` | DATE | Required |
| `email` | VARCHAR(255) | Required, unique |
| `glucose` | FLOAT | mg/dL (50–500) |
| `haemoglobin` | FLOAT | g/dL (5–20) |
| `cholesterol` | FLOAT | mg/dL (100–400) |
| `remarks` | TEXT | AI-generated assessment |
| `created_at` | DATETIME | Auto |
| `updated_at` | DATETIME | Auto |

---

## REST API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | API health check |
| `GET` | `/patients` | List patients (`?page`, `per_page`, `q`) |
| `POST` | `/patients` | Create patient + AI remarks |
| `GET` | `/patients/:id` | Get patient by ID |
| `PUT` | `/patients/:id` | Update patient + refresh AI remarks |
| `DELETE` | `/patients/:id` | Delete patient |
| `POST` | `/predict` | Run prediction on vitals (no save) |
| `POST` | `/patients/:id/predict` | Re-run prediction for existing patient |

### Example request

```http
POST /patients
Content-Type: application/json

{
  "full_name": "Jane Doe",
  "date_of_birth": "1990-05-15",
  "email": "jane@example.com",
  "glucose": 95,
  "haemoglobin": 13.5,
  "cholesterol": 180
}
```

### Example success response

```json
{
  "success": true,
  "data": {
    "id": 1,
    "full_name": "Jane Doe",
    "remarks": "AI Health Prediction (confidence: 88%)\n...",
    "prediction": {
      "source": "huggingface",
      "combined_prediction": "No significant risk indicators detected",
      "confidence_score": 0.88,
      "risk_level": "Low"
    }
  },
  "message": "Patient created"
}
```

---

## Installation

### Prerequisites

- **Python** 3.10 or higher  
- **Node.js** 18 or higher  
- **npm** (included with Node.js)  
- **Git**

### 1. Clone the repository

```bash
git clone https://github.com/bhavyasrii04/health_prediction.git
cd health_prediction
```

### 2. Backend setup

```bash
cd backend
python -m venv venv
```

**Windows (PowerShell):**

```powershell
.\venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python run.py
```

**macOS / Linux:**

```bash
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python run.py
```

Backend runs at **http://localhost:5000**

### 3. Frontend setup

Open a **second terminal**:

```bash
cd frontend
npm install
cp .env.example .env   # Linux/Mac
copy .env.example .env # Windows    
npm run dev
```

Frontend runs at **http://localhost:3000**

### 4. Verify installation

| Check | URL |
|-------|-----|
| API health | http://localhost:5000/health |
| Web app | http://localhost:3000 |

---

## API Setup (Hugging Face)

AI remarks use the [Hugging Face Inference API](https://huggingface.co/docs/api-inference/index). Without a token, the app still works using the **local rule-based fallback**.

### Steps

1. Create a free account at [huggingface.co](https://huggingface.co/join).
2. Go to **Settings → Access Tokens** and create a token with **Read** access.  
   https://huggingface.co/settings/tokens
3. Copy `backend/.env.example` to `backend/.env`.
4. Set your token:

```env
HUGGINGFACE_API_KEY=hf_your_token_here
HF_MODEL_ID=google/flan-t5-base
HF_API_TIMEOUT=30
```

5. Restart the Flask server.

### Environment variables (backend)

| Variable | Required | Description |
|----------|----------|-------------|
| `SECRET_KEY` | Recommended | Flask secret key |
| `DATABASE_URL` | Optional | Defaults to SQLite in `instance/` |
| `HUGGINGFACE_API_KEY` | For cloud AI | Hugging Face API token |
| `HF_MODEL_ID` | Optional | Model ID (default: `google/flan-t5-base`) |
| `CORS_ORIGINS` | Optional | Comma-separated frontend URLs |

### Environment variables (frontend)

| Variable | Description |
|----------|-------------|
| `VITE_API_URL` | Flask base URL (e.g. `http://localhost:5000`). Empty uses Vite dev proxy. |

---

## AI Prediction Logic

1. **Primary:** Hugging Face model receives a prompt to analyze glucose, haemoglobin, and cholesterol and return a brief assessment.
2. **Fallback:** Local `prediction_service` applies clinical thresholds:
   - Glucose > 140 → diabetes risk flag  
   - Cholesterol > 240 → heart disease risk flag  
   - Haemoglobin < 12 → anemia risk flag  
3. **Output:** Combined prediction, confidence score, risk level (`Low` / `Moderate` / `High`), and formatted `remarks` saved to the database.

---



## Screenshots

### Dashboard
![Dashboard](docs/screenshots/dashboard.png)

### Add Patient
![Add Patient](docs/screenshots/add-patient.png)

### Edit Patient
![Edit Patient](docs/screenshots/edit-patient.png)





---

## Running Tests

```bash
cd backend
.\venv\Scripts\activate          # Windows
python -m unittest discover -s tests -v
```

Covers prediction rules, Hugging Face client (mocked), and API error handling.

---

## Production Build (optional)

```bash
# Frontend static build
cd frontend
npm run build

# Backend (example)
cd backend
gunicorn --bind 0.0.0.0:5000 --workers 4 wsgi:app
```

Set `FLASK_ENV=production`, `FLASK_DEBUG=0`, and a strong `SECRET_KEY` in production.

---

## Future Enhancements

- [ ] User authentication (JWT / OAuth) and role-based access  
- [ ] Patient history charts (Chart.js) for vitals over time  
- [ ] PDF export of health reports  
- [ ] Docker Compose for one-command local deployment  
- [ ] PostgreSQL support for production databases  
- [ ] CI/CD pipeline (GitHub Actions) with automated tests  
- [ ] Fine-tuned medical LLM or dedicated health API integration  
- [ ] Unit and E2E tests for React (Vitest, Playwright)  
- [ ] Dark mode and accessibility (WCAG) audit  
- [ ] Admin dashboard with analytics and bulk import (CSV)

---

## Skills Demonstrated

| Area | Highlights |
|------|------------|
| **Frontend** | Component design, custom hooks, Axios service layer, responsive Bootstrap UI |
| **Backend** | REST API design, SQLAlchemy ORM, validation, error handling, blueprints |
| **Integration** | Hugging Face API, graceful degradation, environment configuration |
| **Software craft** | Separation of concerns, `.env` secrets, README documentation, git-friendly structure |

---

## License

MIT License — free for educational and portfolio use.

---

## Author

**TULLURU BHAVYA SRI**  
[GitHub](https://github.com/bhavyasrii04) 
[LinkedIn](https://www.linkedin.com/in/tulluru-bhavya-sri-5b53b830b/) ·
[Email](mailto:bhavyatulluru@gmail.com)

---

<p align="center">
  <sub>Built with React, Flask, SQLite, Bootstrap, and Hugging Face · For learning and demonstration</sub>
</p>
