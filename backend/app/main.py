# 숙소추천 — FastAPI 앱 진입점
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db import BASE, ENGINE
from app.routes import accommodations, sessions


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 시작하기 전에 테이블 생성 (프로토타입용 — 운영 시 Alembic으로 교체)
    BASE.metadata.create_all(ENGINE)
    yield


app = FastAPI(
    title="숙소 추천 에이전트 API",
    description="치안까지 비교하는 숙소 추천 에이전트 백엔드 (v1 비AI + AI 슬롯)",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS — 프론트엔드 개발 서버 접속 허용
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


# 라우트 등록
app.include_router(sessions.router, prefix="/api", tags=["sessions"])
app.include_router(accommodations.router, prefix="/api", tags=["accommodations"])
