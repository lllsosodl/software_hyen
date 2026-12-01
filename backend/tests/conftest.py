import os
import tempfile

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

_TEST_DB = tempfile.mktemp(suffix=".db")
_TEST_DB_URL = f"sqlite:///{_TEST_DB}"

_test_engine = create_engine(_TEST_DB_URL, connect_args={"check_same_thread": False})
_test_session = sessionmaker(bind=_test_engine)

import app.db as _db_module

_db_module.ENGINE = _test_engine
_db_module.SESSION = _test_session


@pytest.fixture(scope="session")
def client():
    from app.db import BASE

    BASE.metadata.create_all(_test_engine)

    def override_get_db():
        db = _test_session()
        try:
            yield db
        finally:
            db.close()

    from app.main import app
    from app.db import get_db

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as c:
        yield c

    BASE.metadata.drop_all(_test_engine)
    _test_engine.dispose()
    if os.path.exists(_TEST_DB):
        os.remove(_TEST_DB)


@pytest.fixture
def db_session(client):
    from app.db import SESSION

    session = SESSION()
    yield session
    session.close()
