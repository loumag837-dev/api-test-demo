"""配置加载：默认读 config/settings.yaml，可用环境变量 ENV 切换 dev / prod。"""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent.parent
CONFIG_FILE = ROOT / "config" / "settings.yaml"


@lru_cache(maxsize=1)
def get_config() -> dict[str, Any]:
    with open(CONFIG_FILE, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    env = os.getenv("ENV", cfg.get("env", "dev"))
    if env not in cfg["environments"]:
        raise ValueError(f"未知环境: {env}，可选: {list(cfg['environments'])}")

    cfg["env"] = env
    cfg["current"] = cfg["environments"][env]
    return cfg
