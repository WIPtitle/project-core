import sys
import types

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.config.handlers import get_exception_handlers

_real_bindings = sys.modules.get("app.config.bindings")
_fake_bindings = types.ModuleType("app.config.bindings")
_fake_bindings.inject = lambda c: c
sys.modules["app.config.bindings"] = _fake_bindings
try:
    from app.routers.impl.config_router import ConfigRouter
    from app.routers.impl.coordinates_router import CoordinatesRouter
    from app.routers.impl.date_range_router import DateRangeRouter
    from app.routers.impl.schedule_router import ScheduleRouter
    from app.routers.impl.setup_router import SetupRouter
    from app.routers.impl.zone_router import ZoneRouter
finally:
    if _real_bindings is None:
        del sys.modules["app.config.bindings"]
    else:
        sys.modules["app.config.bindings"] = _real_bindings


class User:
    permissions = []


class StubAuth:
    async def get_authenticated_user(self, token):
        return User() if token == "Bearer good" else None


class StubService:
    async def get_valve_server(self):
        return None

    async def get_coordinates(self):
        return None

    async def get_all_zones(self):
        return []

    async def get_all_setups(self):
        return []

    async def get_schedules_for_setup(self, setup_id):
        return []

    async def get_date_ranges_for_setup(self, setup_id):
        return []

    async def get_zone_status(self):
        return {"zones": []}


@pytest.fixture(scope="module")
def client():
    app = FastAPI()
    for exc, handler in get_exception_handlers():
        app.add_exception_handler(exc, handler)
    svc, auth = StubService(), StubAuth()
    for r in (ConfigRouter(svc, auth), CoordinatesRouter(svc, auth), SetupRouter(svc, auth),
              ScheduleRouter(svc, auth), DateRangeRouter(svc, auth), ZoneRouter(svc, auth, object())):
        app.include_router(r.get_fastapi_router())
    return TestClient(app)


PATHS = [
    "/config/valve-server", "/config/coordinates", "/setups/", "/setups/1/schedules/",
    "/setups/1/date-ranges/", "/zones/", "/zones/status", "/zones/mismatch",
]
GOOD = {"Authorization": "Bearer good"}


@pytest.mark.parametrize("path", PATHS)
def test_without_token_is_401(client, path):
    assert client.get(path).status_code == 401
    assert client.get(path, headers={"Authorization": "Bearer bad"}).status_code == 401


@pytest.mark.parametrize("path", PATHS)
def test_with_token_is_200(client, path):
    assert client.get(path, headers=GOOD).status_code == 200


def test_status_stream_still_requires_auth_token(client):
    assert client.get("/zones/status/stream").status_code == 401
    assert client.get("/zones/status/stream?auth_token=bad").status_code == 401
