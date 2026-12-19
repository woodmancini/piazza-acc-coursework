import os

# test-only secret
# must run before all other imports/modules
os.environ["JWT_SECRET"] = "test-only-secret-not-for-deployment-123456789"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timezone, timedelta

from application import create_app
from database import get_db
from clock import get_now

# inject this dependency so we can have controllable clock
class FakeClock:
    def __init__(self, start: datetime | None = None):
        self.current = start or datetime(2026, 12, 18, 12, 0, tzinfo=timezone.utc)

    def __call__(self) -> datetime:
        return self.current

    def advance(self, offset: timedelta) -> None:
        self.current += offset

@pytest.fixture
def clock():
    return FakeClock(datetime(2026, 12, 18, 12, 0, tzinfo=timezone.utc))

@pytest.fixture
def client(tmp_path, clock):
    engine = create_engine(
        f"sqlite:///{tmp_path / 'auth-test.db'}",
        connect_args={"check_same_thread": False},
    )
    sessions = sessionmaker(bind=engine)
    app = create_app(engine)

    def override_db():
        with sessions() as session:
            yield session

    # swaps get_db for override_db which returns a session for the test database
    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_now] = clock

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        engine.dispose()