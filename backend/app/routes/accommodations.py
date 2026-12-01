# 숙소추천 — 숙소(Accommodation) 라우트
from fastapi import APIRouter, Depends, HTTPException

from app.db import get_db
from app.schemas import AccommodationCreate, AccommodationResponse, AccommodationUpdate
from app.models import Accommodation, ComparisonSession

router = APIRouter()


# ──────────────────────────────────────────────
# 세션 소속 숙소 CRUD
# ──────────────────────────────────────────────

@router.post("/sessions/{session_id}/accommodations", response_model=AccommodationResponse)
def add_accommodation(
    session_id: int,
    data: AccommodationCreate,
    db=Depends(get_db),
) -> Accommodation:
    # 세션 존재 확인
    session = db.query(ComparisonSession).filter_by(id=session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="세션을 찾을 수 없습니다")

    accom = Accommodation(session_id=session_id, **data.model_dump(exclude_none=True))
    db.add(accom)
    db.commit()
    db.refresh(accom)
    return accom


@router.get("/accommodations/{accommodation_id}", response_model=AccommodationResponse)
def get_accommodation(
    accommodation_id: int,
    db=Depends(get_db),
) -> Accommodation:
    accom = db.query(Accommodation).filter_by(id=accommodation_id).first()
    if not accom:
        raise HTTPException(status_code=404, detail="숙소를 찾을 수 없습니다")
    return accom


@router.put("/accommodations/{accommodation_id}", response_model=AccommodationResponse)
def update_accommodation(
    accommodation_id: int,
    data: AccommodationUpdate,
    db=Depends(get_db),
) -> Accommodation:
    accom = db.query(Accommodation).filter_by(id=accommodation_id).first()
    if not accom:
        raise HTTPException(status_code=404, detail="숙소를 찾을 수 없습니다")

    update_data = data.model_dump(exclude_none=True)
    for key, value in update_data.items():
        setattr(accom, key, value)

    db.commit()
    db.refresh(accom)
    return accom


@router.delete("/accommodations/{accommodation_id}")
def delete_accommodation(
    accommodation_id: int,
    db=Depends(get_db),
) -> dict[str, str]:
    accom = db.query(Accommodation).filter_by(id=accommodation_id).first()
    if not accom:
        raise HTTPException(status_code=404, detail="숙소를 찾을 수 없습니다")
    db.delete(accom)
    db.commit()
    return {"ok": "accommodation deleted"}
