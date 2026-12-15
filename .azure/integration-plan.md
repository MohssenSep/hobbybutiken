# Integration Plan

## Backend
- Folder: `backend`
- Framework: FastAPI
- Run locally: `docker compose up --build` (API available through `http://localhost:8080/api`)
- Direct container command: `uvicorn app.main:app --host 0.0.0.0 --port 8000`
- Build image: `docker build -t hobbyshop-api ./backend`
- Health: `GET /api/health`

## Frontend
- Folder: `frontend`
- Static HTML/CSS/vanilla JavaScript; Nginx container
- Build: `docker build -t hobbyshop-web ./frontend`
- API seam: `frontend/app.js`, `const API = "/api"` and `api()` fetch helper
- Keep the frontend and API same-origin behind `frontend/nginx.conf`
- No mock API state or mock dataset files are present

## API routes
- `GET /api/health`
- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/me`
- `GET /api/products`
- `GET /api/admin/products` (admin)
- `POST /api/products` (admin)
- `PATCH /api/products/{id}` (admin)
- `DELETE /api/products/{id}` (admin)
- `POST /api/orders`
- `GET /api/orders`
- `GET /api/orders/{id}`

## Database
- PostgreSQL 16 through Docker Compose
- Schema creation: SQLAlchemy `create_all` at API startup
- Migration tool/directory: none; create migrations before future schema evolution
- Connection env var: `DATABASE_URL`
- Explicit requirement: no seed data for real-person or production use; startup contains only four synthetic products and one synthetic local admin
- Do not add seed data beyond synthetic development fixtures

## Configuration
- `JWT_SECRET`
- `ADMIN_EMAIL`
- `ADMIN_PASSWORD`
- `CORS_ORIGINS`

## Shared types
- No separate shared package. API schemas are in `backend/app/schemas.py`; frontend uses runtime JSON.

## Services
- Essential: PostgreSQL, FastAPI API, Nginx static frontend
- Enhancement: none. Payment, shipping, inventory and deployment are excluded.
