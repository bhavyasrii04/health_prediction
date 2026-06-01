# Health Prediction Frontend (v3)

React 18 + Vite + Bootstrap 5 patient management UI.

## Pages

| Route | Page |
|-------|------|
| `/` | Dashboard — stats cards, searchable table, pagination |
| `/patients/add` | Add Patient |
| `/patients/:id/edit` | Edit Patient |

## Features

- Responsive layout (table on desktop, cards on mobile)
- Bootstrap cards & components
- Server-side pagination & search (`?page=&per_page=&q=`)
- Client-side form validation
- Toast notifications
- AI remarks auto-filled by backend on create/update

## Architecture (Flask connection)

```
pages/ ──► hooks/ ──► services/ ──► api.js (Axios) ──► Flask :5000
```

| Layer | Files |
|-------|--------|
| **api.js** | Axios instance, error normalization, `unwrapResponse` |
| **patientService.js** | CRUD: `getAll`, `getById`, `create`, `update`, `remove` |
| **usePatients** | Dashboard list, search, pagination, delete, `refresh()` |
| **usePatient** | Load / create / update single patient |

## Run

```powershell
cd frontend
npm install
npm run dev
```

Backend must run on http://localhost:5000

## Environment

```
VITE_API_URL=http://localhost:5000
```

Vite dev proxy forwards `/patients`, `/predict`, `/health` to Flask.
