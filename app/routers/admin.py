from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException, Request, status
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import create_access_token, get_current_admin, verify_password
from app.config import settings
from app.database import get_db
from app.models import AccessCountrySummary, AccessDailySummary, AccessEvent, AccessPageSummary
from app.schemas import (
    AdminSummaryOut,
    DailyVisit,
    DeviceSplit,
    EventRow,
    EventsPage,
    PageVisit,
    TokenOut,
    TokenRequest,
)

limiter = Limiter(key_func=get_remote_address)
router = APIRouter(prefix="/admin", tags=["admin"])


@router.post("/token", response_model=TokenOut)
@limiter.limit("5/minute")
async def login(request: Request, body: TokenRequest):
    if body.username != settings.admin_username or not verify_password(body.password, settings.admin_password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token = create_access_token(body.username)
    return TokenOut(access_token=token)


@router.get("/summary", response_model=AdminSummaryOut, dependencies=[Depends(get_current_admin)])
async def admin_summary(db: AsyncSession = Depends(get_db)):
    since_7 = date.today() - timedelta(days=7)
    since_30 = date.today() - timedelta(days=30)

    daily_7 = (
        await db.execute(
            select(AccessDailySummary)
            .where(AccessDailySummary.date >= since_7)
            .order_by(AccessDailySummary.date)
        )
    ).scalars().all()

    daily_30 = (
        await db.execute(
            select(AccessDailySummary)
            .where(AccessDailySummary.date >= since_30)
            .order_by(AccessDailySummary.date)
        )
    ).scalars().all()

    page_rows = (
        await db.execute(
            select(AccessPageSummary.page, func.sum(AccessPageSummary.visits).label("visits"))
            .where(AccessPageSummary.date >= since_7)
            .group_by(AccessPageSummary.page)
            .order_by(func.sum(AccessPageSummary.visits).desc())
            .limit(10)
        )
    ).all()

    country_rows = (
        await db.execute(
            select(AccessCountrySummary.country, func.sum(AccessCountrySummary.visits).label("visits"))
            .where(AccessCountrySummary.date >= since_7)
            .group_by(AccessCountrySummary.country)
            .order_by(func.sum(AccessCountrySummary.visits).desc())
            .limit(10)
        )
    ).all()

    total_mobile = sum(r.mobile for r in daily_7)
    total_desktop = sum(r.desktop for r in daily_7)
    total = sum(r.total for r in daily_7)

    return AdminSummaryOut(
        daily_visits=[DailyVisit(date=r.date, total=r.total, mobile=r.mobile, desktop=r.desktop) for r in daily_7],
        daily_visits_30d=[DailyVisit(date=r.date, total=r.total, mobile=r.mobile, desktop=r.desktop) for r in daily_30],
        top_pages=[PageVisit(page=r.page, visits=r.visits) for r in page_rows],
        top_countries=[PageVisit(page=r.country, visits=r.visits) for r in country_rows],
        devices=DeviceSplit(mobile=total_mobile, desktop=total_desktop, unknown=max(total - total_mobile - total_desktop, 0)),
        total_7d=total,
    )


@router.get("/events", response_model=EventsPage, dependencies=[Depends(get_current_admin)])
async def list_events(
    db: AsyncSession = Depends(get_db),
    page: int = 1,
    page_size: int = 50,
    event_page: str | None = None,
    device: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
):
    q = select(AccessEvent)
    if event_page:
        q = q.where(AccessEvent.page == event_page)
    if device:
        q = q.where(AccessEvent.device == device)
    if date_from:
        q = q.where(func.date(AccessEvent.created_at) >= date_from)
    if date_to:
        q = q.where(func.date(AccessEvent.created_at) <= date_to)

    total = (await db.execute(select(func.count()).select_from(q.subquery()))).scalar_one()
    rows = (
        await db.execute(q.order_by(AccessEvent.created_at.desc()).offset((page - 1) * page_size).limit(page_size))
    ).scalars().all()

    return EventsPage(
        items=[EventRow.model_validate(r) for r in rows],
        total=total,
        page=page,
        page_size=page_size,
    )
