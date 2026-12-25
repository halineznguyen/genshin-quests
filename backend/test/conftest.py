import os
import tempfile

# Point the app at a throwaway SQLite file BEFORE it is imported,
# so tests never touch the real database.
_tmp = tempfile.mkdtemp(prefix="quest_tests_")
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp}/test.db"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event

from app.database import engine
from app.schema.quest_schema import Base
from main import app


@event.listens_for(engine, "connect")
def _enable_fk(dbapi_conn, _):
    dbapi_conn.execute("PRAGMA foreign_keys=ON")


@pytest.fixture(autouse=True)
def clean_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture
def client():
    return TestClient(app)
