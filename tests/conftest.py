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
from test_case import TEST_USERS
from test_auth import USER

# inject this dependency so we can have controllable clock
class FakeClock:
    def __init__(self, start: datetime | None = None):
        self.current = start or datetime(2026, 12, 18, 12, 0, tzinfo=timezone.utc)

    def __call__(self) -> datetime:
        return self.current

    def advance(self, offset: timedelta) -> None:
        self.current += offset

@pytest.fixture
def auth_headers(client):
    headers = {}
    for user in TEST_USERS:
        client.post("/auth/register", json=user)
        login = client.post("/auth/login", json=user)
        token = login.json()["access_token"]
        headers[user["username"]] = {"Authorization": f"Bearer {token}"}
    return headers

@pytest.fixture
def user_auth_header(client):
    client.post("/auth/register", json=USER)
    login = client.post("/auth/login", json=USER)
    token = login.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def clock():
    return FakeClock(datetime(2026, 12, 18, 12, 0, tzinfo=timezone.utc))

@pytest.fixture
def app_factory(tmp_path, clock):

    engine = create_engine(
        f"sqlite:///{tmp_path / 'test.db'}",
        connect_args={"check_same_thread": False},
    )
    sessions = sessionmaker(bind=engine)
    apps = []

    def make_app():
        app = create_app(engine)

        def override_db():
            with sessions() as session:
                yield session

        app.dependency_overrides[get_db] = override_db
        app.dependency_overrides[get_now] = clock
        apps.append(app)
        return app

    yield make_app
    for app in apps:
        app.dependency_overrides.clear()
    engine.dispose()

@pytest.fixture
def client(app_factory):
    with TestClient(app_factory()) as test_client:
        yield test_client