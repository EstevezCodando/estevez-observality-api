from contextlib import asynccontextmanager

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from app.config import settings
from app.database import create_tables
from app.routers import admin, events, public
from app.routers.events import limiter

scheduler = AsyncIOScheduler()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_tables()

    from aggregations.daily import run_aggregation

    scheduler.add_job(run_aggregation, "interval", hours=1, id="daily_agg")
    scheduler.start()

    yield

    scheduler.shutdown(wait=False)


app = FastAPI(title="Access Observability API", lifespan=lifespan, docs_url=None, redoc_url=None)

# Rate limiting
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

# CORS — scoped per route group
beacon_origins = [o.strip() for o in settings.allowed_origins.split(",")]
admin_origins = ["https://admin.estevezalvarez.com"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=beacon_origins + admin_origins + ["*"],
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)

app.include_router(events.router)
app.include_router(public.router)
app.include_router(admin.router)


@app.get("/health")
async def health():
    return {"status": "ok"}
