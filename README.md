# HopIn — AI Travel Itinerary Planner (v2)

A rebuild of HopIn on a modern, agentic architecture: the LLM doesn't just
format data it's handed — it actively calls tools to search real places and
check real travel times, then returns a guaranteed-structured itinerary.

## What changed from the original build

| Area | Before | Now |
|---|---|---|
| LLM usage | Single prompt → parse text response | Agentic tool-calling loop (search, route-check, then structured final answer) |
| Places data | Direct Places API call, no caching | Cached, with a `search_places` tool the agent calls only when needed |
| Routing | ORS called once for a fixed stop list | Agent checks travel time *before* committing to a day's stops |
| Output format | Parsed free text | Schema-guaranteed via a `build_itinerary` tool call |
| Frontend | Static request/response | Streams live agent progress (SSE) instead of a blank spinner |
| Deployment | Single Dockerfile | docker-compose with Redis cache layer |

## Architecture

```
frontend/  Next.js 14 (App Router) + Tailwind
              → POST /api/itinerary/stream (proxied to backend)

backend/   FastAPI
  services/llm_agent.py   agent loop (Anthropic tool use)
  services/places.py      Google Places API (New), cached
  services/routing.py     OpenRouteService matrix + nearest-neighbor ordering
  services/cache.py       Redis (or in-memory fallback)
  routers/itinerary.py    POST /api/itinerary, POST /api/itinerary/stream (SSE)
```

The agent has three tools: `search_places`, `estimate_travel_time`, and
`build_itinerary` (its final answer, schema-enforced). This keeps every
place name, address, and rating in the output grounded in a real API call —
no hallucinated venues.

## Running it

### 1. Configure API keys

```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

Fill in `backend/.env`:
- `ANTHROPIC_API_KEY` — from console.anthropic.com
- `GOOGLE_PLACES_API_KEY` — enable "Places API (New)" in Google Cloud Console
- `ORS_API_KEY` — free at openrouteservice.org/dev

The app runs without any of these (using mock/estimated data), so you can
explore the UI and flow before wiring up real credentials.

### 2. Run with Docker Compose

```bash
docker compose up --build
```

- Frontend: http://localhost:3000
- Backend docs: http://localhost:8000/docs

### 3. Local dev without Docker

```bash
# backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload

# frontend (separate terminal)
cd frontend
npm install
npm run dev
```

## Notes on the pieces you'll likely swap in for production

- **Auth / user accounts**: none yet — add NextAuth.js or Clerk on the
  frontend, and a `users`/`trips` table (Postgres) on the backend to persist
  itineraries per user.
- **Rate limiting**: add `slowapi` on FastAPI in front of `/api/itinerary`
  since each request triggers several paid API calls.
- **Observability**: wire OpenTelemetry + Sentry — you especially want
  per-agent-run latency/cost tracking since LLM calls dominate both.
- **Map rendering**: the `lat`/`lng` on every `Place` are ready to hand to
  Mapbox GL or `@react-google-maps/api` for a visual route — not wired up
  in this scaffold to keep it framework-light.
