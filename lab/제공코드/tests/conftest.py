# tests/conftest.py
import os
import uuid

import httpx
import pytest

BASE_URL = os.environ.get("BASE_URL", "http://127.0.0.1:3000")


@pytest.fixture
def client():
    with httpx.Client(base_url=BASE_URL, timeout=5.0) as c:
        yield c


@pytest.fixture
def first_menu_name(client):
    res = client.get("/api/daily-menu")
    assert res.status_code == 200
    return res.json()["data"][0]["name"]


@pytest.fixture
def sender():
    # 테스트마다 구분되는 실습용 가명. 다른 테스트의 데이터와 섞이지 않게 한다.
    return f"test-{uuid.uuid4().hex[:8]}"
