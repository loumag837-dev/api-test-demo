"""用户接口自动化测试用例。

覆盖：健康检查、登录鉴权（正/反）、未授权拦截、数据驱动新增、
完整 CRUD 链路、分页参数校验。
"""
from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from common.asserts import assert_fields, assert_json, assert_status

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "user_cases.yaml"
CREATE_CASES = yaml.safe_load(DATA_FILE.read_text(encoding="utf-8"))["create_users"]


@pytest.mark.smoke
def test_health(client):
    resp = client.get("/health")
    assert_status(resp, 200)
    assert_json(resp, status="ok")


@pytest.mark.smoke
def test_login_success(client):
    resp = client.post("/api/login", json={"username": "tester", "password": "123456"})
    assert_status(resp, 200)
    assert_fields(resp, "token", "username")


def test_login_wrong_password(client):
    resp = client.post("/api/login", json={"username": "tester", "password": "wrong"})
    assert_status(resp, 401)


def test_request_without_token_rejected(client):
    """未携带 token 访问受保护接口，必须返回 401。"""
    resp = client.get("/api/users")
    assert_status(resp, 401)


@pytest.mark.parametrize("case", CREATE_CASES, ids=lambda c: c["case"])
def test_create_user(auth_client, case):
    """数据驱动：合法数据建成功，缺字段必须被拦截。"""
    resp = auth_client.post("/api/users", json=case["payload"])
    assert_status(resp, case["expected_status"])
    if case["expected_status"] == 201:
        assert_fields(resp, "id", "name", "email")


@pytest.mark.smoke
def test_user_crud_flow(auth_client):
    """完整链路：创建 -> 查询 -> 修改 -> 删除 -> 确认已删除。"""
    created = auth_client.post("/api/users", json={"name": "王五", "email": "wangwu@test.com"})
    assert_status(created, 201)
    uid = created.json()["id"]

    got = auth_client.get(f"/api/users/{uid}")
    assert_status(got, 200)
    assert_json(got, name="王五", email="wangwu@test.com")

    updated = auth_client.put(f"/api/users/{uid}", json={"name": "王五-已改", "email": "ww@test.com"})
    assert_status(updated, 200)
    assert_json(updated, name="王五-已改")

    deleted = auth_client.delete(f"/api/users/{uid}")
    assert_status(deleted, 204)

    assert_status(auth_client.get(f"/api/users/{uid}"), 404)


def test_list_users_pagination(auth_client):
    resp = auth_client.get("/api/users", params={"page": 1, "size": 2})
    assert_status(resp, 200)
    assert_fields(resp, "total", "page", "size", "items")
    assert len(resp.json()["items"]) <= 2
