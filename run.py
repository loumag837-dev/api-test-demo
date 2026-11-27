"""一键执行入口：python run.py

会跑全部用例，并在 reports/report.html 生成可视化报告。
只跑冒烟用例：python run.py -m smoke
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "reports" / "report.html"
REPORT.parent.mkdir(parents=True, exist_ok=True)

if __name__ == "__main__":
    code = subprocess.call(
        [sys.executable, "-m", "pytest", f"--html={REPORT}", "--self-contained-html", *sys.argv[1:]]
    )
    print(f"\n报告已生成: {REPORT}")
    sys.exit(code)
