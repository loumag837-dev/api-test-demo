"""断言助手：失败时输出响应内容，减少来回调试。"""
from __future__ import annotations

import requests


def assert_status(resp: requests.Response, expected: int) -> None:
    assert resp.status_code == expected, (
        f"状态码不符：期望 {expected}，实际 {resp.status_code}，响应体={resp.text[:300]}"
    )


def assert_json(resp: requests.Response, **expected: object) -> None:
    body = resp.json()
    for key, value in expected.items():
        assert body.get(key) == value, f"字段 {key} 不符：期望 {value}，实际 {body.get(key)}"


def assert_fields(resp: requests.Response, *fields: str) -> None:
    body = resp.json()
    missing = [f for f in fields if f not in body]
    assert not missing, f"响应缺少字段 {missing}，实际响应={body}"
