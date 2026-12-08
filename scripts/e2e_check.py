#!/usr/bin/env python3
"""화면 실조작 검증 (Playwright) — 18개 항목.

정적 서버를 이 프로세스 안에서 띄우고, 실제 브라우저로 검색·필터·선택·내보내기·
키보드 이동·딥링크를 눌러 확인한다. 실패하면 종료코드 1.

사용법:  python scripts/e2e_check.py [--headed] [--shots snapshots]
"""
from __future__ import annotations

import argparse
import functools
import http.server
import os
import pathlib
import socketserver
import sys
import threading

ROOT = pathlib.Path(__file__).resolve().parents[1]

# 헤드리스 크로미움이 쓰는 공유 라이브러리 (design-17 하네스와 같은 경로)
for cand in (pathlib.Path("/workspace/pwlibs"), pathlib.Path.home() / "pwlibs"):
    if cand.exists():
        os.environ["LD_LIBRARY_PATH"] = str(cand) + ":" + os.environ.get("LD_LIBRARY_PATH", "")

from playwright.sync_api import sync_playwright  # noqa: E402


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):  # 조용히
        pass


def serve(directory: pathlib.Path, port: int = 0):
    handler = functools.partial(Quiet, directory=str(directory))
    httpd = socketserver.TCPServer(("127.0.0.1", port), handler)
    httpd.allow_reuse_address = True
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, f"http://127.0.0.1:{httpd.server_address[1]}/"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", default="snapshots")
    ap.add_argument("--headed", action="store_true")
    args = ap.parse_args()

    httpd, base = serve(ROOT)
    shots = ROOT / args.shots
    shots.mkdir(parents=True, exist_ok=True)

    results: list[tuple[str, bool, str]] = []

    def check(name: str, ok: bool, detail: str = "") -> None:
        results.append((name, bool(ok), detail))
        print(("  ✓ " if ok else "  ✗ ") + name + (f" — {detail}" if detail else ""))

    console_errors: list[str] = []
    page_errors: list[str] = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=not args.headed)
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: page_errors.append(str(e)))
        page.goto(base + "index.html", wait_until="load")
        page.wait_for_selector("#tree .row", timeout=15000)
        page.wait_for_timeout(400)

        # 1. 문서 신원
        check("title·h1·데이터 로드", page.locator("h1").count() == 1 and "족보" in page.title(),
              page.title())
        check("공유·발행 메타", page.locator('meta[property="og:image"]').count() == 1
              and page.locator('link[rel="canonical"]').count() == 1
              and page.locator('link[rel="apple-touch-icon"]').count() == 1)

        # 2. 인물 수·행 수
        meta = page.locator("#listMeta").inner_text()
        rows = page.locator("#tree .row").count()
        check("트리 렌더", rows > 10 and "3,266" in meta, f"{rows}행 · {meta[:40]}")

        # 3. 검색 (한자)
        page.fill("#q", "謙")
        page.wait_for_timeout(250)
        filtered = page.locator("#tree .row").count()
        mark = page.locator("#tree mark").count()
        check("한자 검색·강조", 0 < filtered < rows and mark > 0, f"{filtered}행 · mark {mark}")

        # 4. 검색 초기화
        page.fill("#q", "")
        page.wait_for_timeout(200)
        check("검색 초기화", page.locator("#tree .row").count() == rows, f"{rows}행 복귀")

        # 5. 이름 검색
        page.fill("#q", "설겸복")
        page.wait_for_timeout(250)
        check("이름 검색", page.locator("#tree .row").count() == 1, "1행")

        # 6. 행 선택 → 상세
        page.locator("#tree .row").first.click()
        page.wait_for_selector("#detail .d-name", timeout=5000)
        name = page.locator("#detail .d-name .ko").inner_text()
        has_memo = page.locator("#detail .memo").count() > 0
        check("행 선택 → 상세", name == "설겸복" and has_memo, f"{name} · 원문메모 {has_memo}")

        # 7. 딥링크 반영
        check("주소 해시 갱신", page.url.endswith("#p=0"), page.url.split("/")[-1])

        # 8. 키보드 이동
        page.fill("#q", "")
        page.wait_for_timeout(200)
        page.locator("#tree .row").first.focus()
        page.keyboard.press("ArrowDown")
        focused = page.evaluate("document.activeElement && document.activeElement.dataset.id")
        check("키보드 ↓ 이동", focused is not None and focused != "0", f"포커스 id={focused}")

        # 9. 접기/펼치기
        before = page.locator("#tree .row").count()
        page.click("#btnCollapse")
        page.wait_for_timeout(200)
        collapsed = page.locator("#tree .row").count()
        page.click("#btnExpand")
        page.wait_for_timeout(300)
        expanded = page.locator("#tree .row").count()
        check("접기·펼치기", collapsed < before < expanded, f"{collapsed} < {before} < {expanded}")

        # 10. 세대 필터
        page.select_option("#fGen", "7")
        page.wait_for_timeout(300)
        gen7 = page.locator("#tree .row").count()
        gen7_hits = page.evaluate("[...document.querySelectorAll('#tree .row .gen')].filter(e=>e.textContent==='7세').length")
        check("세대 필터", gen7 > 0 and gen7_hits >= gen7 / 2, f"{gen7}행 (7세 {gen7_hits})")
        page.select_option("#fGen", "")
        page.wait_for_timeout(200)

        # 11. 파 필터
        page.select_option("#fBranch", "좌윤공파")
        page.wait_for_timeout(300)
        branch_rows = page.locator("#tree .row").count()
        check("파 필터", 0 < branch_rows < expanded, f"{branch_rows}행")
        page.select_option("#fBranch", "")
        page.wait_for_timeout(200)

        # 12. 유형 칩
        page.click('.chip[data-type="inlaw"]')
        page.wait_for_timeout(300)
        inlaw_rows = page.locator("#tree .row").count()
        tag = page.locator("#tree .tag.f").count()
        check("사위(壻) 칩", 0 < inlaw_rows and tag > 0, f"{inlaw_rows}행 · 壻 {tag}")
        page.click('.chip[data-type="all"]')
        page.wait_for_timeout(200)

        # 13. 통계 막대 → 세대 필터
        page.locator('#genChart .bar').nth(9).click()
        page.wait_for_timeout(300)
        chart_gen = page.input_value("#fGen")
        check("통계 막대 연동", chart_gen != "", f"선택 세대 {chart_gen}")
        page.select_option("#fGen", "")
        page.wait_for_timeout(200)

        # 14. 확인 목록 → 인물 열기
        page.locator("#checkTable tbody tr td.who button").first.click()
        page.wait_for_timeout(400)
        opened = page.locator("#detail .d-name .ko").count() > 0
        check("확인 목록 → 인물", opened, page.locator("#detail .warn-box").count() and "확인 필요 표시" or "")

        # 15. CSV 내보내기
        with page.expect_download(timeout=15000) as dl:
            page.click("#btnCsv")
        download = dl.value
        path = download.path()
        size = pathlib.Path(path).stat().st_size if path else 0
        check("CSV 내보내기", size > 1000, f"{download.suggested_filename} {size//1024}KB")

        # 16. 인쇄 호출
        page.evaluate("window.__printed = 0; window.print = function () { window.__printed += 1; };")
        page.click("#btnPrint")
        page.wait_for_timeout(200)
        printed = page.evaluate("window.__printed")
        check("인쇄 호출", isinstance(printed, int) and printed >= 1, f"__printed={printed}")

        # 17. 허브 내비게이션 로드
        page.wait_for_timeout(600)
        check("hub-nav 연동", page.evaluate("Boolean(window.__hubNavLoaded)"))

        # 18. 콘솔 오류 0
        ignorable = ("favicon", "Failed to load resource: the server responded with a status of 404")
        real_errors = [e for e in console_errors + page_errors if not any(k in e for k in ignorable)]
        check("콘솔·페이지 오류 0", len(real_errors) == 0, "; ".join(real_errors[:2]))

        # 스크린샷 (1920 · 390)
        page.set_viewport_size({"width": 1920, "height": 1080})
        page.goto(base + "index.html", wait_until="load")
        page.wait_for_selector("#tree .row")
        page.wait_for_timeout(700)
        page.screenshot(path=str(shots / "jokbo-1920.png"))
        page.locator("#tree .row").nth(1).click()
        page.wait_for_timeout(400)
        page.screenshot(path=str(shots / "jokbo-detail-1920.png"))
        page.set_viewport_size({"width": 390, "height": 844})
        page.goto(base + "index.html", wait_until="load")
        page.wait_for_selector("#tree .row")
        page.wait_for_timeout(700)
        page.screenshot(path=str(shots / "jokbo-390.png"))
        overflow = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        check("390px 가로 넘침 0", overflow <= 1, f"{overflow}px")

        browser.close()

    httpd.shutdown()
    passed = sum(1 for _, ok, _ in results if ok)
    print(f"\n{passed}/{len(results)} 통과")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
