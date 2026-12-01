# 숙소추천 — SQLAlchemy 모델
import datetime
from typing import Optional

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, relationship

from app.db import BASE


class ComparisonSession(BASE):
    __tablename__ = "comparison_session"

    id: Mapped[int] = Column(Integer, primary_key=True, autoincrement=True)
    region: Mapped[str] = Column(String(200), nullable=False)
    budget_str: Mapped[str] = Column(String(200), nullable=False)
    budget_amount: Mapped[Optional[int]] = Column(Integer, nullable=True)
    currency: Mapped[Optional[str]] = Column(String(10), nullable=True)
    situation: Mapped[Optional[str]] = Column(Text, nullable=True)
    situation_profile: Mapped[Optional[str]] = Column(String(30), nullable=True)
    created_at: Mapped[datetime.datetime] = Column(
        DateTime, default=func.now(), nullable=False
    )
    updated_at: Mapped[Optional[datetime.datetime]] = Column(
        DateTime, nullable=True, onupdate=func.now()
    )

    accommodations = relationship(
        "Accommodation", back_populates="session", cascade="all, delete-orphan"
    )


class Accommodation(BASE):
    __tablename__ = "accommodation"

    id: Mapped[int] = Column(Integer, primary_key=True, autoincrement=True)
    session_id: Mapped[int] = Column(
        Integer, ForeignKey("comparison_session.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = Column(String(300), nullable=False)
    address: Mapped[str] = Column(String(500), nullable=False)
    nearest_station: Mapped[str] = Column(String(200), nullable=False)
    url: Mapped[Optional[str]] = Column(Text, nullable=True)
    photo_url: Mapped[Optional[str]] = Column(Text, nullable=True)
    source_1: Mapped[Optional[str]] = Column(Text, nullable=True)
    source_2: Mapped[Optional[str]] = Column(Text, nullable=True)
    confirmed_exists: Mapped[bool] = Column(Boolean, default=False, nullable=False)
    notes: Mapped[Optional[str]] = Column(Text, nullable=True)
    created_at: Mapped[datetime.datetime] = Column(
        DateTime, default=func.now(), nullable=False
    )

    session = relationship("ComparisonSession", back_populates="accommodations")
    result = relationship(
        "ComparisonResult", back_populates="accommodation", uselist=False, cascade="all, delete-orphan"
    )


class ComparisonResult(BASE):
    __tablename__ = "comparison_result"

    id: Mapped[int] = Column(Integer, primary_key=True, autoincrement=True)
    accommodation_id: Mapped[int] = Column(
        Integer, ForeignKey("accommodation.id", ondelete="CASCADE"), nullable=False, unique=True
    )
    price_band: Mapped[str] = Column(String(300), nullable=False)
    price_reconfirm: Mapped[bool] = Column(Boolean, default=False, nullable=False)
    cleanliness: Mapped[str] = Column(String(500), nullable=False)
    cleanliness_reconfirm: Mapped[bool] = Column(Boolean, default=False, nullable=False)
    safety_near_grade: Mapped[Optional[str]] = Column(String(10), nullable=True)
    safety_near_reason: Mapped[Optional[str]] = Column(Text, nullable=True)
    safety_near_source: Mapped[Optional[str]] = Column(Text, nullable=True)
    safety_near_reconfirm: Mapped[bool] = Column(Boolean, default=False, nullable=False)
    safety_route_grade: Mapped[Optional[str]] = Column(String(10), nullable=True)
    safety_route_reason: Mapped[Optional[str]] = Column(Text, nullable=True)
    safety_route_source: Mapped[Optional[str]] = Column(Text, nullable=True)
    safety_route_reconfirm: Mapped[bool] = Column(Boolean, default=False, nullable=False)
    station: Mapped[Optional[str]] = Column(String(200), nullable=True)
    walk_minutes: Mapped[Optional[int]] = Column(Integer, nullable=True)
    walk_route: Mapped[Optional[str]] = Column(Text, nullable=True)
    route_note: Mapped[Optional[str]] = Column(Text, nullable=True)
    price_score: Mapped[Optional[int]] = Column(Integer, nullable=True)
    cleanliness_score: Mapped[Optional[int]] = Column(Integer, nullable=True)
    safety_near_score: Mapped[Optional[int]] = Column(Integer, nullable=True)
    safety_route_score: Mapped[Optional[int]] = Column(Integer, nullable=True)
    total_score: Mapped[Optional[int]] = Column(Integer, nullable=True)
    rank: Mapped[Optional[int]] = Column(Integer, nullable=True)
    reason_line: Mapped[Optional[str]] = Column(Text, nullable=True)
    reconfirm_list: Mapped[Optional[str]] = Column(Text, nullable=True)
    sources: Mapped[Optional[str]] = Column(Text, nullable=True)
    conclusion: Mapped[Optional[str]] = Column(Text, nullable=True)
    disclaimer_used: Mapped[bool] = Column(Boolean, default=False, nullable=False)
    updated_at: Mapped[Optional[datetime.datetime]] = Column(
        DateTime, nullable=True, onupdate=func.now()
    )

    accommodation = relationship("Accommodation", back_populates="result")
