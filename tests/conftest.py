"""Set DATABASE_URL before importing application modules (engine binds at import time)."""

import os
import tempfile
from pathlib import Path

_db_path = Path(tempfile.mkdtemp()) / "pytest_finance.db"
os.environ["DATABASE_URL"] = f"sqlite:///{_db_path.as_posix()}"

from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient


@pytest.fixture(scope="session")
def test_app():
    from app.main import app

    return app


@pytest.fixture
def client(test_app) -> Generator[TestClient, None, None]:
    with TestClient(test_app) as c:
        yield c


@pytest.fixture
def admin_headers(client: TestClient) -> dict[str, str]:
    from tests.helpers import bearer, token_for

    tok = token_for(client, "admin@example.com", "Adminpass123")
    return bearer(tok)


@pytest.fixture
def analyst_headers(client: TestClient) -> dict[str, str]:
    from tests.helpers import bearer, token_for

    tok = token_for(client, "analyst@example.com", "Analystpass123")
    return bearer(tok)


@pytest.fixture
def viewer_headers(client: TestClient) -> dict[str, str]:
    from tests.helpers import bearer, token_for

    tok = token_for(client, "viewer@example.com", "Viewerpass123")
    return bearer(tok)
