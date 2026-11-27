"""全局 fixture：自动拉起 Mock 服务、提供 HTTP 客户端与登录态客户端。

设计要点：
1. api_server 是 session 级 fixture，整套用例只启动一次服务，跑完自动关闭；
2. client 未登录，auth_client 已注入 token，两者相互独立，避免用例互相污染；
3. 端口动态分配，不会和你本机已占用端口冲突。
"""
from __future__ import annotations

import socket
import threading
import time

import pytest
import requests
import uvicorn

from common.config import get_config
from common.http_client import HttpClient
from mock_server.app import app


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


@pytest.fixture(scope="session")
def api_server():
    port = _free_port()
    server = uvicorn.Server(
        uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning")
    )
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    base_url = f"http://127.0.0.1:{port}"
    for _ in range(50):  # 最多等 5 秒
        try:
            if requests.get(f"{base_url}/health", timeout=1).status_code == 200:
                break
        except requests.RequestException:
            time.sleep(0.1)
    else:
        raise RuntimeError("Mock 服务启动超时")

    yield base_url

    server.should_exit = True
    thread.join(timeout=3)


@pytest.fixture(scope="session")
def client(api_server: str) -> HttpClient:
    env = get_config()["current"]
    return HttpClient(api_server, timeout=env["timeout"], retries=env.get("retry", 0))


@pytest.fixture(scope="session")
def token(client: HttpClient) -> str:
    auth = get_config()["auth"]
    resp = client.post("/api/login", json={"username": auth["username"], "password": auth["password"]})
    assert resp.status_code == 200, f"登录失败: {resp.text}"
    return resp.json()["token"]


@pytest.fixture(scope="session")
def auth_client(api_server: str, token: str) -> HttpClient:
    env = get_config()["current"]
    auth_client = HttpClient(api_server, timeout=env["timeout"], retries=env.get("retry", 0))
    auth_client.set_token(token)
    return auth_client
