# estevez-observality-api

Privacy-first web analytics microservice for [estevezalvarez.com](https://estevezalvarez.com).

No third-party trackers. No raw IPs stored. No cookies.

## Stack

- **FastAPI** — async REST API
- **PostgreSQL 16** — raw events (90-day TTL) + daily/page/country summary tables
- **SQLAlchemy 2 async** — ORM
- **APScheduler** — hourly aggregation job
- **SlowAPI** — rate limiting (10 req/min on beacon, 5/min on login)
- **JWT HS256** — admin authentication
- **Docker Compose** — dev and prod variants
- **Nginx** — reverse proxy + admin SPA serving
- **Certbot** — automatic TLS

## Endpoints

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| POST | `/access-events` | — | Receive beacon (rate-limited 10/min) |
| GET | `/public/summary` | — | 7-day aggregated metrics |
| POST | `/admin/token` | username+password | Login → JWT (rate-limited 5/min) |
| GET | `/admin/summary` | JWT | Full analytics (7d + 30d, pages, countries) |
| GET | `/admin/events` | JWT | Paginated raw events with filters |
| GET | `/health` | — | Liveness check |

## Quick start (dev)

```bash
cp .env.example .env
# Edit .env — set POSTGRES_PASSWORD, SECRET_KEY, ADMIN_PASSWORD_HASH

docker compose up --build
# API: http://localhost:8000
# Health: http://localhost:8000/health
```

Generate admin password hash:
```bash
python -c "import bcrypt; print(bcrypt.hashpw(b'yourpassword', bcrypt.gensalt()).decode())"
```

Generate secret key:
```bash
openssl rand -hex 32
```

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

## Production deploy

```bash
# On VPS (Ubuntu)
git clone https://github.com/EstevezCodando/estevez-observality-api.git
cd estevez-observality-api
cp .env.example .env   # fill in prod values

docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d

# First-time TLS (after DNS points to server)
docker compose run --rm certbot certonly --webroot \
  -w /var/www/certbot \
  -d api.estevezalvarez.com \
  -d admin.estevezalvarez.com \
  --email estevezcodando@gmail.com --agree-tos --no-eff-email
```

## Data model

```
access_event          — raw events, purged after 90 days
access_daily_summary  — total/mobile/desktop per day
access_page_summary   — visits per page per day
access_country_summary — visits per country per day (requires GeoIP DB)
```

## Privacy

- IP address is used only to derive country/city (optional, via MaxMind GeoLite2) and is never stored
- No cookies set
- Beacon uses `navigator.sendBeacon` — non-blocking, silent on failure
- CORS restricted to `https://estevezalvarez.com` for the beacon endpoint
- Admin dashboard served at `admin.estevezalvarez.com` with JWT auth
