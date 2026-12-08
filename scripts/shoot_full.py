#!/usr/bin/env python3
"""전체 화면(스크롤 포함) 검토용 스크린샷 — 보고·포트폴리오 증빙.

사용법: python scripts/shoot_full.py [출력폴더]
"""
from __future__ import annotations

import functools
import http.server
import os
import pathlib
import socketserver
import sys
import threading

ROOT = pathlib.Path(__file__).resolve().parents[1]
for cand in (pathlib.Path("/workspace/pwlibs"), pathlib.Path.home() / "pwlibs"):
    if cand.exists():
        os.environ["LD_LIBRARY_PATH"] = str(cand) + ":" + os.environ.get("LD_LIBRARY_PATH", "")

from playwright.sync_api import sync_playwright  # noqa: E402


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main() -> int:
    out = ROOT / (sys.argv[1] if len(sys.argv) > 1 else "snapshots")
    out.mkdir(parents=True, exist_ok=True)
    handler = functools.partial(Quiet, directory=str(ROOT))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{httpd.server_address[1]}/"

    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(viewport={"width": 1920, "height": 1080})
        page.goto(base + "index.html", wait_until="load")
        page.wait_for_selector("#tree .row")
        page.wait_for_timeout(900)
        page.screenshot(path=str(out / "jokbo-full-1920.png"), full_page=True)
        # 한 인물을 골라 상세를 채운 상태
        page.locator("#tree .row").nth(2).click()
        page.wait_for_timeout(400)
        page.locator("#viewer").screenshot(path=str(out / "jokbo-viewer-1920.png"))
        page.locator("#detailPane").screenshot(path=str(out / "jokbo-detail-pane-1920.png"))

        page.set_viewport_size({"width": 390, "height": 844})
        page.goto(base + "index.html", wait_until="load")
        page.wait_for_selector("#tree .row")
        page.wait_for_timeout(600)
        page.screenshot(path=str(out / "jokbo-full-390.png"), full_page=True)
        b.close()
    httpd.shutdown()
    print("saved to", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
