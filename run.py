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
REPORT_TITLE = "接口自动化测试报告"


def polish_report(path: Path) -> None:
    """pytest-html 4.x 不支持自定义标题，生成后把文件名标题改成中文标题。"""
    if not path.exists():
        return
    html = path.read_text(encoding="utf-8")
    html = html.replace(
        '<h1 id="title">report.html</h1>', f'<h1 id="title">{REPORT_TITLE}</h1>'
    )
    html = html.replace(f"<title>report.html</title>", f"<title>{REPORT_TITLE}</title>")
    path.write_text(html, encoding="utf-8")


if __name__ == "__main__":
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    code = subprocess.call(
        [sys.executable, "-m", "pytest", f"--html={REPORT}", "--self-contained-html", *sys.argv[1:]]
    )
    if code == 0:
        polish_report(REPORT)
    print(f"\n报告已生成: {REPORT}")
    sys.exit(code)
