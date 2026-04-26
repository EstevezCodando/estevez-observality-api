from datetime import date, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import AccessDailySummary, AccessPageSummary
from app.schemas import DailyVisit, DeviceSplit, PageVisit, PublicSummaryOut

router = APIRouter(prefix="/public", tags=["public"])


@router.get("/summary", response_model=PublicSummaryOut)
async def public_summary(db: AsyncSession = Depends(get_db)):
    since = date.today() - timedelta(days=7)

    daily_rows = (
        await db.execute(
            select(AccessDailySummary)
            .where(AccessDailySummary.date >= since)
            .order_by(AccessDailySummary.date)
        )
    ).scalars().all()

    page_rows = (
        await db.execute(
            select(
                AccessPageSummary.page,
                AccessPageSummary.visits.label("visits"),
            )
            .where(AccessPageSummary.date >= since)
            .group_by(AccessPageSummary.page)
            .order_by(AccessPageSummary.visits.desc())
            .limit(5)
        )
    ).all()

    daily_visits = [DailyVisit(date=r.date, total=r.total, mobile=r.mobile, desktop=r.desktop) for r in daily_rows]
    top_pages = [PageVisit(page=r.page, visits=r.visits) for r in page_rows]

    total_mobile = sum(r.mobile for r in daily_rows)
    total_desktop = sum(r.desktop for r in daily_rows)
    total = sum(r.total for r in daily_rows)
    unknown = total - total_mobile - total_desktop

    return PublicSummaryOut(
        daily_visits=daily_visits,
        top_pages=top_pages,
        devices=DeviceSplit(mobile=total_mobile, desktop=total_desktop, unknown=max(unknown, 0)),
        total_7d=total,
    )
