#!/usr/bin/env python3
"""라이브 사이트 실조작 점검 — 배포된 주소에서 트리·검색·상세·내보내기를 확인한다.

사용법: python scripts/live_check.py
"""
from __future__ import annotations

import os
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
for cand in (pathlib.Path("/workspace/pwlibs"), pathlib.Path.home() / "pwlibs"):
    if cand.exists():
        os.environ["LD_LIBRARY_PATH"] = str(cand) + ":" + os.environ.get("LD_LIBRARY_PATH", "")

from playwright.sync_api import sync_playwright  # noqa: E402

URL = "https://changgi.github.io/jokbo-tree-viewer/"
SHOTS = ROOT / "snapshots"


def main() -> int:
    SHOTS.mkdir(exist_ok=True)
    errors: list[str] = []
    results = []

    def check(name, ok, detail=""):
        results.append((name, bool(ok), detail))
        print(("  ✓ " if ok else "  ✗ ") + name + (f" — {detail}" if detail else ""))

    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(viewport={"width": 1920, "height": 1080})
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(URL, wait_until="load")
        page.wait_for_selector("#tree .row", timeout=40000)
        page.wait_for_timeout(700)
        rows = page.locator("#tree .row").count()
        check("라이브 트리", rows > 10, f"{rows}행 · {page.title()[:30]}")

        page.fill("#q", "謙")
        page.wait_for_timeout(400)
        filtered = page.locator("#tree .row").count()
        check("라이브 검색", 0 < filtered < rows, f"{filtered}행")

        page.fill("#q", "")
        page.wait_for_timeout(300)
        page.locator("#tree .row").nth(2).click()
        page.wait_for_timeout(400)
        check("라이브 인물 상세", page.locator("#detail .d-name").count() == 1,
              page.locator("#detail .d-name .ko").inner_text())

        with page.expect_download(timeout=20000) as dl:
            page.click("#btnCsv")
        size = pathlib.Path(dl.value.path()).stat().st_size
        check("라이브 CSV 내보내기", size > 10000, f"{size // 1024}KB")

        page.wait_for_timeout(500)
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(300)
        page.screenshot(path=str(SHOTS / "live-1920.png"))
        page.locator("#detailPane").screenshot(path=str(SHOTS / "live-detail-1920.png"))

        page.set_viewport_size({"width": 390, "height": 844})
        page.wait_for_timeout(700)
        overflow = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        check("라이브 390px 넘침 0", overflow <= 1, f"{overflow}px")
        page.screenshot(path=str(SHOTS / "live-390.png"))

        net = [e for e in errors if "favicon" not in e]
        check("라이브 콘솔 오류 0", not net, "; ".join(net[:2])[:120])
        b.close()

    passed = sum(1 for _, ok, _ in results if ok)
    print(f"\n{passed}/{len(results)} 통과")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
