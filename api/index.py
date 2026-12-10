# Vercel 서버리스 진입점 — backend/app (FastAPI)을 /api/* 로 노출한다.
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "backend"))

# Vercel은 쓰기 가능한 경로가 /tmp 뿐이다 (프로토타입용 — 콜드스타트 시 데이터 초기화됨).
os.environ.setdefault("DB_PATH", "sqlite:////tmp/app.db")

from app.db import BASE, ENGINE  # noqa: E402
from app.main import app  # noqa: E402,F401  (Vercel이 `app`을 ASGI 앱으로 사용)

# 서버리스에서는 lifespan 이벤트가 실행되지 않을 수 있으므로 import 시점에 테이블 생성
BASE.metadata.create_all(ENGINE)
