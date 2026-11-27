"""本地 Mock 服务：一个最小可用的「用户管理」API（登录 + 增删改查 + 分页）。

作用：让整套用例完全离线可跑，不依赖任何外网服务。
真实项目里把 config/settings.yaml 的 base_url 指向被测环境，用例无需改动。
"""
from __future__ import annotations

from fastapi import FastAPI, Header, HTTPException, Query, Response
from pydantic import BaseModel

app = FastAPI(title="Demo User API", version="1.0.0")

TOKEN = "demo-token-2024"
USERS: dict[int, dict] = {}
_seq = {"id": 0}


class LoginIn(BaseModel):
    username: str
    password: str


class UserIn(BaseModel):
    name: str
    email: str


def _check_auth(authorization: str | None) -> None:
    if authorization != f"Bearer {TOKEN}":
        raise HTTPException(status_code=401, detail="未授权：token 缺失或错误")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/api/login")
def login(body: LoginIn) -> dict:
    if body.username == "tester" and body.password == "123456":
        return {"token": TOKEN, "username": body.username}
    raise HTTPException(status_code=401, detail="用户名或密码错误")


@app.get("/api/users")
def list_users(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    authorization: str | None = Header(default=None),
) -> dict:
    _check_auth(authorization)
    items = list(USERS.values())
    start = (page - 1) * size
    return {"total": len(items), "page": page, "size": size, "items": items[start:start + size]}


@app.post("/api/users", status_code=201)
def create_user(body: UserIn, authorization: str | None = Header(default=None)) -> dict:
    _check_auth(authorization)
    _seq["id"] += 1
    user = {"id": _seq["id"], **body.model_dump()}
    USERS[user["id"]] = user
    return user


@app.get("/api/users/{uid}")
def get_user(uid: int, authorization: str | None = Header(default=None)) -> dict:
    _check_auth(authorization)
    if uid not in USERS:
        raise HTTPException(status_code=404, detail="用户不存在")
    return USERS[uid]


@app.put("/api/users/{uid}")
def update_user(uid: int, body: UserIn, authorization: str | None = Header(default=None)) -> dict:
    _check_auth(authorization)
    if uid not in USERS:
        raise HTTPException(status_code=404, detail="用户不存在")
    USERS[uid].update(body.model_dump())
    return USERS[uid]


@app.delete("/api/users/{uid}", status_code=204)
def delete_user(uid: int, authorization: str | None = Header(default=None)) -> Response:
    _check_auth(authorization)
    if uid not in USERS:
        raise HTTPException(status_code=404, detail="用户不存在")
    USERS.pop(uid)
    return Response(status_code=204)
