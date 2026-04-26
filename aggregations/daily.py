"""Hourly aggregation job — upserts summary tables, purges events older than 90 days."""

import asyncio
from datetime import date, timedelta

from sqlalchemy import delete, func, select, text
from sqlalchemy.dialects.postgresql import insert

from app.database import AsyncSessionLocal
from app.models import AccessCountrySummary, AccessDailySummary, AccessEvent, AccessPageSummary


async def run_aggregation():
    yesterday = date.today() - timedelta(days=1)

    async with AsyncSessionLocal() as db:
        # --- daily summary ---
        row = (
            await db.execute(
                select(
                    func.count().label("total"),
                    func.sum(func.cast(AccessEvent.device == "mobile", type_=func.count().type)).label("mobile"),
                    func.sum(func.cast(AccessEvent.device == "desktop", type_=func.count().type)).label("desktop"),
                ).where(func.date(AccessEvent.created_at) == yesterday)
            )
        ).one()

        await db.execute(
            insert(AccessDailySummary)
            .values(date=yesterday, total=row.total or 0, mobile=row.mobile or 0, desktop=row.desktop or 0)
            .on_conflict_do_update(
                index_elements=["date"],
                set_={"total": row.total or 0, "mobile": row.mobile or 0, "desktop": row.desktop or 0},
            )
        )

        # --- page summary ---
        page_rows = (
            await db.execute(
                select(AccessEvent.page, func.count().label("visits"))
                .where(func.date(AccessEvent.created_at) == yesterday)
                .group_by(AccessEvent.page)
            )
        ).all()

        for pr in page_rows:
            await db.execute(
                insert(AccessPageSummary)
                .values(date=yesterday, page=pr.page, visits=pr.visits)
                .on_conflict_do_update(index_elements=["date", "page"], set_={"visits": pr.visits})
            )

        # --- country summary ---
        country_rows = (
            await db.execute(
                select(AccessEvent.country, func.count().label("visits"))
                .where(func.date(AccessEvent.created_at) == yesterday)
                .where(AccessEvent.country.isnot(None))
                .group_by(AccessEvent.country)
            )
        ).all()

        for cr in country_rows:
            await db.execute(
                insert(AccessCountrySummary)
                .values(date=yesterday, country=cr.country, visits=cr.visits)
                .on_conflict_do_update(index_elements=["date", "country"], set_={"visits": cr.visits})
            )

        # --- purge raw events older than 90 days ---
        cutoff = date.today() - timedelta(days=90)
        await db.execute(
            delete(AccessEvent).where(AccessEvent.created_at < text(f"'{cutoff}'::timestamptz"))
        )

        await db.commit()


if __name__ == "__main__":
    asyncio.run(run_aggregation())
