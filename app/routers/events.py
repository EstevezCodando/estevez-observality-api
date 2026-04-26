from fastapi import APIRouter, Depends, Request, status
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy.ext.asyncio import AsyncSession

from app import geo
from app.database import get_db
from app.models import AccessEvent
from app.schemas import AccessEventIn

limiter = Limiter(key_func=get_remote_address)
router = APIRouter(tags=["events"])


@router.post("/access-events", status_code=status.HTTP_201_CREATED)
@limiter.limit("10/minute")
async def receive_event(
    request: Request,
    payload: AccessEventIn,
    db: AsyncSession = Depends(get_db),
):
    ip = request.headers.get("X-Forwarded-For", request.client.host if request.client else "")
    ip = ip.split(",")[0].strip()
    country, city = geo.lookup(ip)

    event = AccessEvent(
        page=payload.page,
        referrer=payload.referrer,
        lang=payload.lang,
        device=payload.device,
        tz=payload.tz,
        country=country,
        city=city,
    )
    db.add(event)
    await db.commit()
    return {"status": "ok"}
