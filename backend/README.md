# Patient API — Production Flask Backend

REST API for patient health records with SQLite, SQLAlchemy, validation, and JSON error responses.

## Structure

```
backend/
├── run.py              # Development server
├── wsgi.py             # Production (gunicorn)
├── requirements.txt
├── .env.example
└── app/
    ├── __init__.py     # App factory
    ├── config.py       # Environment-based config
    ├── extensions.py   # SQLAlchemy
    ├── errors.py       # Exception handlers
    ├── validators.py   # Request validation
    ├── api/
    │   └── patients.py # /patients routes
    ├── models/
    │   └── patient.py
    └── utils/
        └── responses.py
```

## Environment Variables

| Variable       | Default              | Description                    |
|----------------|----------------------|--------------------------------|
| `FLASK_ENV`    | `development`        | `development` / `production`   |
| `FLASK_DEBUG`  | `0`                  | `1` enables debug mode         |
| `SECRET_KEY`   | (dev fallback)       | Flask secret key               |
| `DATABASE_URL` | `sqlite:///instance/patients.db` | SQLAlchemy URI      |
| `CORS_ORIGINS` | `*`                  | Comma-separated allowed origins|
| `HOST`         | `0.0.0.0`            | Bind host                      |
| `PORT`         | `5000`               | Bind port                      |

Copy `.env.example` to `.env` and adjust values.

## Setup

```powershell
cd backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python run.py
```

## API Endpoints

| Method | Path                 | Description        |
|--------|----------------------|--------------------|
| GET    | `/health`            | Service health     |
| GET    | `/patients`          | List (paginated)   |
| POST   | `/patients`          | Create patient     |
| GET    | `/patients/<id>`     | Get one patient    |
| PUT    | `/patients/<id>`     | Update patient     |
| DELETE | `/patients/<id>`     | Delete patient     |

### List query params

- `page` (default: 1)
- `per_page` (default: 50, max: 100)

### Create / update body

```json
{
  "full_name": "Jane Doe",
  "date_of_birth": "1990-05-15",
  "email": "jane@example.com",
  "glucose": 95,
  "haemoglobin": 13.5,
  "cholesterol": 180,
  "remarks": "Optional notes"
}
```

### Success response

```json
{
  "success": true,
  "data": { "id": 1, "full_name": "Jane Doe", ... }
}
```

### Error response

```json
{
  "success": false,
  "message": "Validation failed",
  "errors": { "glucose": "Must be between 50.0 and 500.0" }
}
```

## Hugging Face AI Integration

Set `HUGGINGFACE_API_KEY` in `.env` (create a token at https://huggingface.co/settings/tokens).

| Variable | Default | Description |
|----------|---------|-------------|
| `HUGGINGFACE_API_KEY` | — | Inference API token (required for cloud AI) |
| `HF_MODEL_ID` | `google/flan-t5-base` | Model on Hugging Face Hub |
| `HF_API_TIMEOUT` | `30` | Request timeout (seconds) |

Flow:

1. `POST /predict` calls Hugging Face with prompt: *"Analyze the blood test values and provide a brief health assessment."*
2. On success → concise remarks in `remarks` / `ai_assessment`, `source: "huggingface"`
3. On failure (no key, timeout, rate limit) → local rule engine, `source: "local_fallback"`

## Production

```bash
gunicorn --bind 0.0.0.0:5000 --workers 4 wsgi:app
```

Set `FLASK_ENV=production`, `FLASK_DEBUG=0`, and a strong `SECRET_KEY`.
