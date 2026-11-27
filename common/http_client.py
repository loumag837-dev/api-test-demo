"""HTTP 客户端封装：统一 URL 拼接、超时、日志、耗时统计与失败重试。

业务用例只需要 `client.get("/api/users")`，不再关心 requests 细节。
"""
from __future__ import annotations

import time
from typing import Any

import requests

from common.logger import get_logger

log = get_logger()


class HttpClient:
    def __init__(self, base_url: str, timeout: float = 10, retries: int = 0) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.retries = retries
        self.session = requests.Session()
        self.session.headers.update({"Accept": "application/json"})

    def set_token(self, token: str) -> None:
        """登录后注入 token，后续请求自动带 Authorization 头。"""
        self.session.headers["Authorization"] = f"Bearer {token}"

    def request(self, method: str, path: str, **kwargs: Any) -> requests.Response:
        url = f"{self.base_url}{path}"
        kwargs.setdefault("timeout", self.timeout)
        last_error: Exception | None = None

        for attempt in range(1, self.retries + 2):
            started = time.perf_counter()
            try:
                resp = self.session.request(method, url, **kwargs)
            except requests.RequestException as exc:
                last_error = exc
                log.warning("请求异常 %s %s（第 %d 次）: %s", method, url, attempt, exc)
                continue

            cost_ms = (time.perf_counter() - started) * 1000
            log.info("%-6s %-42s -> %s  %.0fms", method.upper(), path, resp.status_code, cost_ms)

            # 5xx 视为服务端临时故障，可重试一次
            if resp.status_code >= 500 and attempt <= self.retries:
                continue
            return resp

        raise RuntimeError(f"请求失败（已重试 {self.retries} 次）: {method} {url}") from last_error

    def get(self, path: str, **kwargs: Any) -> requests.Response:
        return self.request("GET", path, **kwargs)

    def post(self, path: str, **kwargs: Any) -> requests.Response:
        return self.request("POST", path, **kwargs)

    def put(self, path: str, **kwargs: Any) -> requests.Response:
        return self.request("PUT", path, **kwargs)

    def delete(self, path: str, **kwargs: Any) -> requests.Response:
        return self.request("DELETE", path, **kwargs)
