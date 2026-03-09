# Hybrid Ad Platform MVP

Python(FastAPI) + Vue 3(Vite) based MVP for an integrated advertising, recommendation, and search platform.

## Structure

- `backend/`: FastAPI API server
- `frontend/`: Vue dashboard

## Fixed Decisions

- Database: Supabase
- ML model: Logistic Regression
- Auth: none, local single-user runtime on each computer

## Features

- Unified ad, recommendation, and search APIs
- Hybrid deployment configuration metadata for cloud and on-prem
- Real-time ML decision scoring for campaign routing
- Performance and profitability overview dashboard
- Backend-only Supabase access to avoid exposing DB keys in the browser
- Alert center and automated operating suggestions
- Campaign create/update workflow for local operations
- Scenario simulator for budget and profitability planning
- Excel upload for campaigns and search documents
- Search document create/delete management
- Saved recommendation policy settings
- Operation log tracking
- Multi-page frontend: dashboard, operations, data studio
- Stronger visualizations for campaign and recommendation comparison

## Supabase Setup

1. Create a Supabase project.
2. Run [schema.sql](c:\Users\sunny\Desktop\study\advertise_python_vue\supabase\schema.sql) in the SQL editor.
3. Copy `backend/.env.example` to `backend/.env`.
4. Fill `SUPABASE_URL` and `SUPABASE_KEY`.

## Run

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

If `SUPABASE_URL` and `SUPABASE_KEY` are missing, the backend falls back to bundled sample data.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend default URL: `http://localhost:5173`

Backend default URL: `http://localhost:8000`
