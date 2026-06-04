# AI Pinboard Planner

Pinterest-like pinboard app with:
- React + TypeScript + Material UI frontend
- FastAPI backend (REST)
- Python MCP server (pins/boards tools) spawned by the backend over stdio
- Postgres + pgvector for similarity search
- MinIO (S3-compatible) for pin image storage

## Local dev
1. Copy env:
   - `cp .env.example .env`
   - Fill `OPENAI_API_KEY`
2. Start everything:
   - `docker compose up --build`
3. Open:
   - Frontend: http://localhost:5173
   - Backend docs: http://localhost:8000/docs

## Services
- Postgres: `localhost:5432` (db: `pinboard`, user/pass: `postgres`/`postgres`)
- MinIO: http://localhost:9000 (console: http://localhost:9001)
