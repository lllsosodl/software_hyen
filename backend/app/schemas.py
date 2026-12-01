# 숙소추천 — Pydantic 스키마 (v1)
from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


# ──────────────────────────────────────────────
# 세션 (Comparison Session)
# ──────────────────────────────────────────────

class SessionCreate(BaseModel):
    region: str = Field(..., min_length=1, max_length=200)
    budget_str: str = Field(..., min_length=1, max_length=200)
    budget_amount: Optional[int] = None
    currency: Optional[str] = "KRW"
    situation: Optional[str] = None
    situation_profile: Optional[str] = None  # default/alone/late/alone_late/female


class SessionUpdate(BaseModel):
    region: Optional[str] = Field(None, min_length=1, max_length=200)
    budget_str: Optional[str] = Field(None, min_length=1, max_length=200)
    budget_amount: Optional[int] = None
    currency: Optional[str] = None
    situation: Optional[str] = None
    situation_profile: Optional[str] = None


class SessionResponse(BaseModel):
    id: int
    region: str
    budget_str: str
    budget_amount: Optional[int] = None
    currency: Optional[str] = None
    situation: Optional[str] = None
    situation_profile: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class SessionListResponse(BaseModel):
    id: int
    region: str
    budget_str: str
    situation: Optional[str] = None
    situation_profile: Optional[str] = None
    created_at: datetime
    accommodation_count: int = 0
    has_results: bool = False


# ──────────────────────────────────────────────
# 숙소 (Accommodation)
# ──────────────────────────────────────────────

class AccommodationCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=300)
    address: str = Field(..., min_length=1, max_length=500)
    nearest_station: str = Field(..., min_length=1, max_length=200)
    url: Optional[str] = None
    photo_url: Optional[str] = None
    source_1: Optional[str] = None
    source_2: Optional[str] = None
    notes: Optional[str] = None


class AccommodationUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=300)
    address: Optional[str] = Field(None, min_length=1, max_length=500)
    nearest_station: Optional[str] = Field(None, min_length=1, max_length=200)
    url: Optional[str] = None
    photo_url: Optional[str] = None
    source_1: Optional[str] = None
    source_2: Optional[str] = None
    confirmed_exists: Optional[bool] = None
    notes: Optional[str] = None


class AccommodationResponse(BaseModel):
    id: int
    session_id: int
    name: str
    address: str
    nearest_station: str
    url: Optional[str] = None
    photo_url: Optional[str] = None
    source_1: Optional[str] = None
    source_2: Optional[str] = None
    confirmed_exists: bool = False
    notes: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# ──────────────────────────────────────────────
# 비교 결과 (Comparison Result)
# ──────────────────────────────────────────────

GRADE_CHOICES = ("안심", "보통", "주의")


class AccommodationResultCreate(BaseModel):
    accommodation_id: int
    price_band: str = Field(..., min_length=1, max_length=300)
    price_reconfirm: bool = False
    cleanliness: str = Field(..., min_length=1, max_length=500)
    cleanliness_reconfirm: bool = False
    safety_near_grade: Optional[str] = None  # 안심/보통/주의/None=재확인필요
    safety_near_reason: Optional[str] = None
    safety_near_source: Optional[str] = None
    safety_near_reconfirm: bool = False
    safety_route_grade: Optional[str] = None  # 안심/보통/주의/None=재확인필요
    safety_route_reason: Optional[str] = None
    safety_route_source: Optional[str] = None
    safety_route_reconfirm: bool = False
    station: Optional[str] = None
    walk_minutes: Optional[int] = None
    walk_route: Optional[str] = None
    route_note: Optional[str] = None
    price_score: Optional[int] = None
    cleanliness_score: Optional[int] = None
    safety_near_score: Optional[int] = None
    safety_route_score: Optional[int] = None
    total_score: Optional[int] = None
    rank: Optional[int] = None
    reason_line: Optional[str] = None
    reconfirm_list: Optional[str] = None   # JSON 문자열
    sources: Optional[str] = None          # JSON 문자열
    conclusion: Optional[str] = None
    disclaimer_used: bool = False


class ResultsBatchCreate(BaseModel):
    accommodations_results: list[AccommodationResultCreate]


class ResultsCalcRequest(BaseModel):
    accommodations_results: list[AccommodationResultCreate]
    situation_profile: str = "default"
    auto_calc_scores: bool = True


# ──────────────────────────────────────────────
# 점수 체계 내부용 (PRD §9 기반)
# ──────────────────────────────────────────────

GRADE_SCORES: dict[str, int] = {
    "안심": 100,
    "보통": 60,
    "주의": 20,
    "재확인 필요": 40,   # 보통(60)보다 낮게 — 보수적 통일
}

SITUATION_WEIGHTS: dict[str, dict[str, int]] = {
    "default":      {"가격": 30, "청결": 25, "숙소주변치안": 25, "가는길안전": 20},
    "alone":        {"가격": 25, "청결": 20, "숙소주변치안": 30, "가는길안전": 25},
    "late":         {"가격": 20, "청결": 20, "숙소주변치안": 25, "가는길안전": 35},
    "alone_late":   {"가격": 15, "청결": 15, "숙소주변치안": 30, "가는길안전": 40},
    "female":       {"가격": 20, "청결": 20, "숙소주변치안": 30, "가는길안전": 30},
}

# 재확인 필요 → 점수 보수 처리 룰
RECONFIRM_SCORES = {
    "price": 50,        # 가격대 정보 없음
    "cleanliness": 50,  # 청결 근거 불충분
    "safety_near": 40,  # 숙소 주변 치안 재확인 필요
    "safety_route": 40, # 가는 길 안전 재확인 필요
}


# ──────────────────────────────────────────────
# 출력 조립 (Export)
# ──────────────────────────────────────────────

class ExportTableRow(BaseModel):
    name: str
    price_band: str
    cleanliness: str
    safety_near_grade: Optional[str] = None
    safety_near_reason: Optional[str] = None
    safety_route_grade: Optional[str] = None
    safety_route_reason: Optional[str] = None
    station: Optional[str] = None
    walk_minutes: Optional[int] = None
    price_reconfirm: bool = False
    cleanliness_reconfirm: bool = False
    safety_near_reconfirm: bool = False
    safety_route_reconfirm: bool = False


class ExportRankingRow(BaseModel):
    rank: int
    name: str
    total_score: int
    reason_line: Optional[str] = None


class ExportResponse(BaseModel):
    table: list[ExportTableRow]
    ranking: list[ExportRankingRow]
    conclusions: list[dict[str, Any]]   # [{name, conclusion}]
    reconfirm_list: list[dict[str, Any]]
    sources: list[dict[str, Any]]
    disclaimer: str
