from datetime import date, datetime

from sqlalchemy import BigInteger, CheckConstraint, Date, DateTime, Integer, String, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class AccessEvent(Base):
    __tablename__ = "access_event"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True)
    page: Mapped[str] = mapped_column(Text, nullable=False, index=True)
    referrer: Mapped[str | None] = mapped_column(Text)
    lang: Mapped[str | None] = mapped_column(String(20))
    device: Mapped[str] = mapped_column(
        String(10),
        CheckConstraint("device IN ('mobile', 'desktop', 'unknown')"),
        default="unknown",
    )
    tz: Mapped[str | None] = mapped_column(String(60))
    country: Mapped[str | None] = mapped_column(String(60))
    city: Mapped[str | None] = mapped_column(String(120))


class AccessDailySummary(Base):
    __tablename__ = "access_daily_summary"
    __table_args__ = (UniqueConstraint("date"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    date: Mapped[date] = mapped_column(Date, nullable=False)
    total: Mapped[int] = mapped_column(Integer, default=0)
    mobile: Mapped[int] = mapped_column(Integer, default=0)
    desktop: Mapped[int] = mapped_column(Integer, default=0)


class AccessPageSummary(Base):
    __tablename__ = "access_page_summary"
    __table_args__ = (UniqueConstraint("date", "page"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    date: Mapped[date] = mapped_column(Date, nullable=False)
    page: Mapped[str] = mapped_column(Text, nullable=False)
    visits: Mapped[int] = mapped_column(Integer, default=0)


class AccessCountrySummary(Base):
    __tablename__ = "access_country_summary"
    __table_args__ = (UniqueConstraint("date", "country"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    date: Mapped[date] = mapped_column(Date, nullable=False)
    country: Mapped[str] = mapped_column(String(60), nullable=False)
    visits: Mapped[int] = mapped_column(Integer, default=0)
