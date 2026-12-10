# software_hyen

숙소 추천 에이전트 (치안까지 비교하는 숙소 추천) — 백엔드 + 프론트엔드 프로젝트.

## 스택

- Backend: Python / FastAPI
- Frontend: React + Vite (JS/TS)
- DB: SQLite (파일 기반)

## 프로젝트 구조

```
.
├── backend/
│   └── app/
│       ├── db.py            # SQLite + SQLAlchemy 설정
│       ├── models.py        # SQLAlchemy 모델
│       ├── schemas.py       # Pydantic 스키마
│       ├── main.py          # FastAPI 앱 진입점
│       └── routes/
│           ├── __init__.py
│           ├── accommodations.py
│           └── sessions.py
├── frontend/
    ├── package.json  
    ├── vercel.json 
    ├── src/
    └── ...
│   └── src/
│       ├── components/
│       └── api/
└── ...
```

## API (v1, 비AI + AI 슬롯 겸용)

상세 설계는 [API-스키마-설계.md](링크) 참조.

## 개발

### 백엔드

```bash
cd backend
pip install fastapi uvicorn sqlalchemy pydantic
uvicorn app.main:app --reload --port 8000
```

### 프론트엔드

```bash
cd frontend
npm install
npm run dev
```
