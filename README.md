# AI-Powered Event Scheduler

A fullstack monorepo for an AI-powered calendar and event scheduling app.

## Stack

| Layer     | Technology                                                    |
|-----------|---------------------------------------------------------------|
| Frontend  | Vite · React · TypeScript · Tailwind v4 · shadcn/ui          |
| Backend   | FastAPI · SQLAlchemy 2 (async) · Alembic · PostgreSQL (Neon) |
| Auth      | Clerk (JWT)                                                   |
| AI        | OpenAI SDK                                                    |
| Hosting   | Vercel (web) · Render (api) · Neon (db)                      |

---

## Monorepo structure

```
/
  apps/
    web/        # Vite + React frontend
    api/        # FastAPI backend
  packages/
    shared/     # Shared TypeScript types + zod schemas
```

---

## Quickstart

### Prerequisites

- **Node.js** ≥ 20, **Yarn** 1.x (`npm install -g yarn`)
- **Python** 3.11+, `pip` or `uv`
- A running **PostgreSQL** instance (local or Neon)

### 1. Install root dependencies

```bash
yarn install
```

### 2. Set up environment variables

```bash
cp .env.example .env
# edit .env with your real values
cp apps/api/.env.example apps/api/.env
# edit apps/api/.env
```

### 3. Set up the API

```bash
cd apps/api
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Run database migrations
alembic upgrade head

# Start the dev server
uvicorn app.main:app --reload --port 8000
```

### 4. Run the web app

```bash
# From the repo root
yarn dev:web
```

### 5. Run everything at once (from root)

```bash
yarn dev        # starts web on :5173 and api on :8000
```

> The `yarn dev` command relies on the API's virtualenv being activated in the
> shell session, or on `uvicorn` being available globally. For a smoother DX,
> activate the virtualenv before running `yarn dev`.

---

## Environment variables

### Frontend (`apps/web/.env`)

| Variable                      | Description                          |
|-------------------------------|--------------------------------------|
| `VITE_API_URL`                | Base URL of the FastAPI backend      |
| `VITE_CLERK_PUBLISHABLE_KEY`  | Clerk publishable key                |

### Backend (`apps/api/.env`)

| Variable          | Description                                   |
|-------------------|-----------------------------------------------|
| `DATABASE_URL`    | Async Postgres URL (`postgresql+asyncpg://…`) |
| `CLERK_JWKS_URL`  | Clerk JWKS endpoint for JWT verification      |
| `OPENAI_API_KEY`  | OpenAI API key for AI parsing                 |
| `ALLOWED_ORIGINS` | CORS allowed origins (comma-separated)        |
| `LOG_LEVEL`       | Logging level (default: `info`)               |

---

## API endpoints

| Method | Path               | Description              |
|--------|--------------------|--------------------------|
| GET    | `/health`          | Health check             |
| GET    | `/events`          | List events (authed)     |
| POST   | `/events`          | Create event (authed)    |
| PATCH  | `/events/{id}`     | Update event (authed)    |
| DELETE | `/events/{id}`     | Delete event (authed)    |
| POST   | `/ai/parse-event`  | AI natural-language parse|

---

## Deployment

### Vercel (frontend)

1. Import the repo into Vercel.
2. Set **Root Directory** to `apps/web`.
3. Add env vars: `VITE_API_URL`, `VITE_CLERK_PUBLISHABLE_KEY`.
4. Deploy — Vercel auto-detects Vite.

### Render (backend)

1. Create a **Web Service** pointing to `apps/api`.
2. **Build command**: `pip install -r requirements.txt && alembic upgrade head`
3. **Start command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. Add all backend env vars in the Render dashboard.

### Neon (database)

1. Create a Neon project and copy the connection string.
2. Set `DATABASE_URL=postgresql+asyncpg://<user>:<password>@<host>/<db>?sslmode=require`
   in both local `.env` and Render env vars.

---

## AI feature demo

1. Make sure `OPENAI_API_KEY` is set.
2. `POST /ai/parse-event` with body:
   ```json
   { "text": "Team standup tomorrow at 9am for 30 minutes", "timezone": "America/New_York" }
   ```
3. The API returns a structured event object validated against the event schema.
