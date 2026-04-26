from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field


class AccessEventIn(BaseModel):
    page: str = Field(max_length=500)
    referrer: str | None = Field(default=None, max_length=500)
    lang: str | None = Field(default=None, max_length=20)
    device: Literal["mobile", "desktop", "unknown"] = "unknown"
    tz: str | None = Field(default=None, max_length=60)


class DailyVisit(BaseModel):
    date: date
    total: int
    mobile: int
    desktop: int


class PageVisit(BaseModel):
    page: str
    visits: int


class DeviceSplit(BaseModel):
    mobile: int
    desktop: int
    unknown: int


class PublicSummaryOut(BaseModel):
    daily_visits: list[DailyVisit]
    top_pages: list[PageVisit]
    devices: DeviceSplit
    total_7d: int


class AdminSummaryOut(PublicSummaryOut):
    daily_visits_30d: list[DailyVisit]
    top_countries: list[PageVisit]


class EventRow(BaseModel):
    id: int
    created_at: datetime
    page: str
    referrer: str | None
    lang: str | None
    device: str
    tz: str | None
    country: str | None

    model_config = {"from_attributes": True}


class EventsPage(BaseModel):
    items: list[EventRow]
    total: int
    page: int
    page_size: int


class TokenRequest(BaseModel):
    username: str
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
