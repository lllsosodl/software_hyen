# 숙소추천 — 세션(Session) + 결과(Result) + Export 라우트
import json
import re
from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from app.db import get_db
from app.schemas import (
    AccommodationResultCreate,
    ExportResponse,
    ExportRankingRow,
    ExportTableRow,
    ResultsBatchCreate,
    ResultsCalcRequest,
    SessionCreate,
    SessionListResponse,
    SessionResponse,
    SessionUpdate,
)
from app.models import (
    Accommodation,
    ComparisonResult,
    ComparisonSession,
)
from app.schemas import GRADE_SCORES, RECONFIRM_SCORES, SITUATION_WEIGHTS  # 점수 체계

router = APIRouter()


# ──────────────────────────────────────────────
# 점수 계산 헬퍼
# ──────────────────────────────────────────────

def _extract_price_upper(price_band: str) -> Optional[int]:
    """가격대 문자열에서 상한값(원 단위)을 추정.

    알아듣는 패턴 예시:
      "8~12만 원대"   → 120000
      "10만 원 이하"  → 100000
    """
    if not price_band:
        return None
    m = re.search(r"(\d{1,4})\s*~\s*(\d{1,4})\s*만\s*원", price_band)
    if m:
        return int(m.group(2)) * 10000
    m = re.search(r"(\d{1,4})\s*만\s*원\s*이하", price_band)
    if m:
        return int(m.group(1)) * 10000
    m = re.search(r"(\d{1,4})\s*만\s*원\s*대", price_band)
    if m:
        return int(m.group(1)) * 10000
    m = re.search(r"^(\d{1,4})\s*만\s*원", price_band)
    if m:
        return int(m.group(1)) * 10000
    return None


def _calc_price_score(price_band: str, price_reconfirm: bool, budget_amount: Optional[int]) -> int:
    if price_reconfirm:
        return RECONFIRM_SCORES["price"]
    upper = _extract_price_upper(price_band)
    if upper is None or budget_amount is None:
        return RECONFIRM_SCORES["price"]
    if upper <= budget_amount:
        ratio = budget_amount / max(upper, 1)
        return min(100, int(80 + ratio * 20))
    elif upper <= budget_amount * 1.3:
        return int(50 + (budget_amount * 1.3 - upper) / (budget_amount * 0.3) * 29)
    else:
        return int(max(0, 49 - (upper - budget_amount * 1.3) / (budget_amount * 0.7) * 49))


def _calc_cleanliness_score(cleanliness: str, cleanliness_reconfirm: bool) -> int:
    if cleanliness_reconfirm:
        return RECONFIRM_SCORES["cleanliness"]
    txt = cleanliness.lower()
    neg = any(k in txt for k in ["곰팡이", "더러", "냄새", "벌레", "먼지"])
    pos = any(k in txt for k in ["청결", "깨끗", "깔끔", "위생"])
    if neg and not pos:
        return int(20)
    if pos and not neg:
        return int(85)
    return int(55)


def _grade_score_or_reconfirm(grade: Optional[str], reconfirm: bool) -> int:
    if grade is None:
        return RECONFIRM_SCORES["safety_near"] if "near" in str(reconfirm) else RECONFIRM_SCORES["safety_route"]
    if reconfirm:
        return RECONFIRM_SCORES.get("safety_near" if "near" in str(grade) else "safety_route", 40)
    return GRADE_SCORES.get(grade, 40)


def _apply_walk_penalty(safety_route_score: int, walk_minutes: Optional[int]) -> int:
    if walk_minutes is not None and walk_minutes > 10:
        if safety_route_score == 100:
            return 60
        if safety_route_score == 60:
            return 20
    return safety_route_score


def calculate_scores(
    item: AccommodationResultCreate,
    session: ComparisonSession,
    situation_profile: str,
) -> dict[str, Optional[int]]:
    weights = SITUATION_WEIGHTS.get(situation_profile, SITUATION_WEIGHTS["default"])

    price_score = _calc_price_score(item.price_band, item.price_reconfirm, session.budget_amount)
    cleanliness_score = _calc_cleanliness_score(item.cleanliness, item.cleanliness_reconfirm)

    near_grade = item.safety_near_grade
    near_reconfirm = item.safety_near_reconfirm
    route_grade = item.safety_route_grade
    route_reconfirm = item.safety_route_reconfirm

    safety_near_score = GRADE_SCORES.get(near_grade, RECONFIRM_SCORES["safety_near"]) if near_grade else RECONFIRM_SCORES["safety_near"]
    if near_reconfirm or near_grade is None:
        safety_near_score = RECONFIRM_SCORES["safety_near"]

    safety_route_score = GRADE_SCORES.get(route_grade, RECONFIRM_SCORES["safety_route"]) if route_grade else RECONFIRM_SCORES["safety_route"]
    if route_reconfirm or route_grade is None:
        safety_route_score = RECONFIRM_SCORES["safety_route"]

    safety_route_score = _apply_walk_penalty(safety_route_score, item.walk_minutes)

    total = int(
        price_score * weights["가격"] / 100
        + cleanliness_score * weights["청결"] / 100
        + safety_near_score * weights["숙소주변치안"] / 100
        + safety_route_score * weights["가는길안전"] / 100
    )

    return {
        "price_score": price_score,
        "cleanliness_score": cleanliness_score,
        "safety_near_score": safety_near_score,
        "safety_route_score": safety_route_score,
        "total_score": total,
    }


# ──────────────────────────────────────────────
# 세션 CRUD
# ──────────────────────────────────────────────

@router.post("/sessions", response_model=SessionResponse)
def create_session(
    data: SessionCreate,
    db=Depends(get_db),
) -> ComparisonSession:
    profile = data.situation_profile
    if not profile and data.situation:
        s = data.situation
        if "밤늦" in s and "혼자" in s:
            profile = "alone_late"
        elif "밤늦" in s:
            profile = "late"
        elif "혼자" in s or "여성" in s:
            profile = "alone" if "여성" not in s else "female"
        else:
            profile = "default"
    elif not profile:
        profile = "default"

    sess = ComparisonSession(
        region=data.region,
        budget_str=data.budget_str,
        budget_amount=data.budget_amount,
        currency=data.currency or "KRW",
        situation=data.situation,
        situation_profile=profile,
    )
    db.add(sess)
    db.commit()
    db.refresh(sess)
    return sess


@router.get("/sessions", response_model=list[SessionListResponse])
def list_sessions(
    db=Depends(get_db),
    limit: int = Query(50, le=200),
) -> list[ComparisonSession]:
    sessions = (
        db.query(ComparisonSession)
        .order_by(ComparisonSession.created_at.desc())
        .limit(limit)
        .all()
    )
    result = []
    for s in sessions:
        accom_count = len(s.accommodations)
        has_results = any(a.result is not None for a in s.accommodations)
        result.append(SessionListResponse(
            id=s.id,
            region=s.region,
            budget_str=s.budget_str,
            situation=s.situation,
            situation_profile=s.situation_profile,
            created_at=s.created_at,
            accommodation_count=accom_count,
            has_results=has_results,
        ))
    return result


@router.get("/sessions/{session_id}", response_model=SessionResponse)
def get_session(
    session_id: int,
    db=Depends(get_db),
) -> ComparisonSession:
    sess = db.query(ComparisonSession).filter_by(id=session_id).first()
    if not sess:
        raise HTTPException(status_code=404, detail="세션을 찾을 수 없습니다")
    return sess


@router.put("/sessions/{session_id}", response_model=SessionResponse)
def update_session(
    session_id: int,
    data: SessionUpdate,
    db=Depends(get_db),
) -> ComparisonSession:
    sess = db.query(ComparisonSession).filter_by(id=session_id).first()
    if not sess:
        raise HTTPException(status_code=404, detail="세션을 찾을 수 없습니다")

    update_data = data.model_dump(exclude_none=True)
    profile = update_data.get("situation_profile")
    if not profile and "situation" in update_data and update_data["situation"]:
        s = update_data["situation"]
        if "밤늦" in s and "혼자" in s:
            profile = "alone_late"
        elif "밤늦" in s:
            profile = "late"
        elif "혼자" in s or "여성" in s:
            profile = "alone" if "여성" not in s else "female"
        else:
            profile = "default"
    if profile:
        update_data["situation_profile"] = profile

    for key, value in update_data.items():
        setattr(sess, key, value)

    db.commit()
    db.refresh(sess)
    return sess


@router.delete("/sessions/{session_id}")
def delete_session(
    session_id: int,
    db=Depends(get_db),
) -> dict[str, str]:
    sess = db.query(ComparisonSession).filter_by(id=session_id).first()
    if not sess:
        raise HTTPException(status_code=404, detail="세션을 찾을 수 없습니다")
    db.delete(sess)
    db.commit()
    return {"ok": "session deleted"}


# ──────────────────────────────────────────────
# 결과(Result) 일괄 입력
# ──────────────────────────────────────────────

@router.post("/sessions/{session_id}/results")
def add_results(
    session_id: int,
    data: ResultsBatchCreate,
    db=Depends(get_db),
) -> dict[str, Any]:
    sess = db.query(ComparisonSession).filter_by(id=session_id).first()
    if not sess:
        raise HTTPException(status_code=404, detail="세션을 찾을 수 없습니다")

    accom_ids = {a.id for a in sess.accommodations}
    for item in data.accommodations_results:
        if item.accommodation_id not in accom_ids:
            raise HTTPException(
                status_code=422,
                detail=f"accommodation_id={item.accommodation_id}이 세션에 속하지 않습니다",
            )

    for item in data.accommodations_results:
        existing = db.query(ComparisonResult).filter_by(accommodation_id=item.accommodation_id).first()
        if existing:
            for key in [
                "price_band", "price_reconfirm", "cleanliness", "cleanliness_reconfirm",
                "safety_near_grade", "safety_near_reason", "safety_near_source", "safety_near_reconfirm",
                "safety_route_grade", "safety_route_reason", "safety_route_source", "safety_route_reconfirm",
                "station", "walk_minutes", "walk_route", "route_note",
                "price_score", "cleanliness_score", "safety_near_score", "safety_route_score",
                "total_score", "rank", "reason_line", "reconfirm_list", "sources", "conclusion",
                "disclaimer_used",
            ]:
                val = getattr(item, key, None)
                if val is not None:
                    setattr(existing, key, val)
        else:
            db_result = ComparisonResult(accommodation_id=item.accommodation_id, **item.model_dump(exclude_none=True, exclude={"accommodation_id"}))
            db.add(db_result)

    db.commit()
    return {"ok": True, "results_count": len(data.accommodations_results)}


# ──────────────────────────────────────────────
# 결과 점수 자동 계산 (AI/수동 공용)
# ──────────────────────────────────────────────

@router.post("/sessions/{session_id}/results/calc")
def calc_results(
    session_id: int,
    data: ResultsCalcRequest,
    db=Depends(get_db),
) -> dict[str, Any]:
    sess = db.query(ComparisonSession).filter_by(id=session_id).first()
    if not sess:
        raise HTTPException(status_code=404, detail="세션을 찾을 수 없습니다")

    accom_ids = {a.id for a in sess.accommodations}
    for item in data.accommodations_results:
        if item.accommodation_id not in accom_ids:
            raise HTTPException(
                status_code=422,
                detail=f"accommodation_id={item.accommodation_id}이 세션에 속하지 않습니다",
            )

    scores_map = {}
    if data.auto_calc_scores:
        for item in data.accommodations_results:
            scores = calculate_scores(item, sess, data.situation_profile)
            scores_map[item.accommodation_id] = scores

    scored = []
    for item in data.accommodations_results:
        if data.auto_calc_scores and item.accommodation_id in scores_map:
            s = scores_map[item.accommodation_id]
            item.price_score = s["price_score"]
            item.cleanliness_score = s["cleanliness_score"]
            item.safety_near_score = s["safety_near_score"]
            item.safety_route_score = s["safety_route_score"]
            item.total_score = s["total_score"]
        scored.append(item)

    scored_sorted = sorted(scored, key=lambda x: (x.total_score or 0), reverse=True)

    profile = data.situation_profile
    late_profiles = {"late", "alone_late"}
    rank_exclude_set = set()
    if profile in late_profiles:
        for i, item in enumerate(scored_sorted):
            if item.safety_route_grade == "주의":
                rank_exclude_set.add(item.accommodation_id)

    for rank_idx, item in enumerate(scored_sorted, start=1):
        if item.accommodation_id not in rank_exclude_set:
            item.rank = rank_idx

    for item in scored_sorted:
        existing = db.query(ComparisonResult).filter_by(accommodation_id=item.accommodation_id).first()
        update_fields = [
            "price_score", "cleanliness_score", "safety_near_score", "safety_route_score",
            "total_score", "rank",
        ]
        if existing:
            for f in update_fields:
                val = getattr(item, f, None)
                if val is not None:
                    setattr(existing, f, val)
        else:
            db_result = ComparisonResult(accommodation_id=item.accommodation_id, **item.model_dump(exclude_none=True, exclude={"accommodation_id"}))
            db.add(db_result)

    db.commit()

    rank_exclude_list = [item.accommodation_id for item in scored_sorted if item.accommodation_id in rank_exclude_set]
    return {
        "ok": True,
        "results_count": len(scored_sorted),
        "rank_exclude_accommodation_ids": rank_exclude_list,
    }


# ──────────────────────────────────────────────
# 결과 목록 조회
# ──────────────────────────────────────────────

@router.get("/sessions/{session_id}/results")
def get_results(
    session_id: int,
    db=Depends(get_db),
) -> list[dict[str, Any]]:
    sess = db.query(ComparisonSession).filter_by(id=session_id).first()
    if not sess:
        raise HTTPException(status_code=404, detail="세션을 찾을 수 없습니다")

    results = []
    for accom in sess.accommodations:
        r = accom.result
        if r:
            results.append({
                "accommodation_id": accom.id,
                "name": accom.name,
                "price_band": r.price_band,
                "price_reconfirm": r.price_reconfirm,
                "cleanliness": r.cleanliness,
                "cleanliness_reconfirm": r.cleanliness_reconfirm,
                "safety_near_grade": r.safety_near_grade,
                "safety_near_reason": r.safety_near_reason,
                "safety_near_source": r.safety_near_source,
                "safety_near_reconfirm": r.safety_near_reconfirm,
                "safety_route_grade": r.safety_route_grade,
                "safety_route_reason": r.safety_route_reason,
                "safety_route_source": r.safety_route_source,
                "safety_route_reconfirm": r.safety_route_reconfirm,
                "station": r.station,
                "walk_minutes": r.walk_minutes,
                "walk_route": r.walk_route,
                "route_note": r.route_note,
                "price_score": r.price_score,
                "cleanliness_score": r.cleanliness_score,
                "safety_near_score": r.safety_near_score,
                "safety_route_score": r.safety_route_score,
                "total_score": r.total_score,
                "rank": r.rank,
                "reason_line": r.reason_line,
                "conclusion": r.conclusion,
            })
    return results


# ──────────────────────────────────────────────
# 출력 조립 (Export) — 비교표·순위·요약·재확인·출처·면책
# ──────────────────────────────────────────────

DISCLAIMER = (
    "이 비교표·치안 등급은 공개 정보를 정리한 참고용이며, 안전을 보증하지 않습니다. "
    "예약·결제·실시간 가격 확인은 사용자가 예약 앱에서 직접 하세요. "
    "실시간 가격은 제공하지 않으며 '예약 앱에서 확인 필요'로 표시합니다."
)


@router.get("/sessions/{session_id}/export", response_model=ExportResponse)
def export_session(
    session_id: int,
    db=Depends(get_db),
) -> ExportResponse:
    sess = db.query(ComparisonSession).filter_by(id=session_id).first()
    if not sess:
        raise HTTPException(status_code=404, detail="세션을 찾을 수 없습니다")

    table_rows: list[ExportTableRow] = []
    ranking_rows: list[ExportRankingRow] = []
    conclusions: list[dict[str, Any]] = []
    reconfirm_rows: list[dict[str, Any]] = []
    sources_rows: list[dict[str, Any]] = []

    for accom in sess.accommodations:
        r = accom.result
        if not r:
            continue

        grade_near = r.safety_near_grade or "재확인 필요"
        grade_route = r.safety_route_grade or "재확인 필요"

        table_rows.append(ExportTableRow(
            name=accom.name,
            price_band=r.price_band,
            cleanliness=r.cleanliness,
            safety_near_grade=grade_near if r.safety_near_grade else "재확인 필요",
            safety_near_reason=r.safety_near_reason,
            safety_route_grade=grade_route if r.safety_route_grade else "재확인 필요",
            safety_route_reason=r.safety_route_reason,
            station=r.station or accom.nearest_station,
            walk_minutes=r.walk_minutes,
            price_reconfirm=r.price_reconfirm,
            cleanliness_reconfirm=r.cleanliness_reconfirm,
            safety_near_reconfirm=r.safety_near_reconfirm,
            safety_route_reconfirm=r.safety_route_reconfirm,
        ))

        if r.total_score is not None and r.rank is not None:
            ranking_rows.append(ExportRankingRow(
                rank=r.rank,
                name=accom.name,
                total_score=r.total_score,
                reason_line=r.reason_line,
            ))

        if r.conclusion:
            conclusions.append({"name": accom.name, "conclusion": r.conclusion})

        if r.price_reconfirm:
            reconfirm_rows.append({"숙소": accom.name, "항목": "가격대", "사유": "후기 기준 가격대만 확인, 실시간 가격 아님"})
        if r.cleanliness_reconfirm:
            reconfirm_rows.append({"숙소": accom.name, "항목": "청결", "사유": "청결 근거 불충분"})
        if r.safety_near_reconfirm or r.safety_near_grade is None:
            reconfirm_rows.append({"숙소": accom.name, "항목": "숙소 주변 치안", "사유": r.safety_near_reason or "경찰 공개 정보·후기 근거 확보 안 됨"})
        if r.safety_route_reconfirm or r.safety_route_grade is None:
            reconfirm_rows.append({"숙소": accom.name, "항목": "가는 길 안전", "사유": r.safety_route_reason or "지도·경로 조회 불가 또는 근거 불충분"})

        if r.safety_near_source:
            sources_rows.append({"숙소": accom.name, "유형": "숙소 주변 치안", "출처": r.safety_near_source})
        if r.safety_route_source:
            sources_rows.append({"숙소": accom.name, "유형": "가는 길 안전", "출처": r.safety_route_source})
        if accom.url:
            sources_rows.append({"숙소": accom.name, "유형": "숙소 정보", "출처": accom.url})

    return ExportResponse(
        table=table_rows,
        ranking=ranking_rows,
        conclusions=conclusions,
        reconfirm_list=reconfirm_rows,
        sources=sources_rows,
        disclaimer=DISCLAIMER,
    )
