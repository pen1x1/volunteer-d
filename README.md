# Volunteer Stack

Independent stack for volunteer system:

- `frontend-3`
- `backend-fastapi-2`
- `volunteer-seed` (one-shot mock data initializer)
- dedicated `postgres`
- dedicated `nginx` (default port `8083`)

## 1) Prepare env files

1. Copy stack vars:
   - `copy .env.example .env` (Windows)
2. Create local service env files:
   - `copy services\\frontend-3\\.env.example services\\frontend-3\\.env`
   - `copy services\\backend-fastapi-2\\.env.example services\\backend-fastapi-2\\.env`

`backend-fastapi-2` env template already uses `postgres` host, which matches this stack compose service.
On startup, `volunteer-seed` runs `seed.py` (idempotent).

## 2) Run

```bash
docker compose up -d --build
```

## 3) Verify

- App: `http://localhost:8083`
- API health: `http://localhost:8083/api/health`
- Stack health: `http://localhost:8083/health`

Seeded test users:
- `admin@volunteer.local` / `admin1234`
- `moderator1@volunteer.local` / `moder1234`
- `moderator2@volunteer.local` / `moder1234`
- `vol1@volunteer.local` / `vol11234`
- `vol2@volunteer.local` / `vol21234`
- `vol3@volunteer.local` / `vol31234`

## 4) Stop

```bash
docker compose down -v
```
