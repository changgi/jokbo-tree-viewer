#!/usr/bin/env python3
"""출시 전 점검 하네스 H1~H7.

  H1 파일·발행 메타   H2 데이터 무결성   H3 비식별·비밀값
  H4 단위 테스트      H5 화면 실조작     H6 디자인 감사   H7 외부 의존

빠른 점검(기본): H1·H2·H3·H4·H7
전체 점검: --with-e2e --with-audit  (브라우저가 필요)

사용법: python harness/check.py [--with-e2e] [--with-audit] [--json 보고서경로]
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import pathlib
import re
import struct
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
PB = []


def ok(key: str, name: str, detail: str = "") -> None:
    PB.append((key, name, True, detail))
    print(f"  ✓ {key} {name}" + (f" — {detail}" if detail else ""))


def bad(key: str, name: str, detail: str = "") -> None:
    PB.append((key, name, False, detail))
    print(f"  ✗ {key} {name}" + (f" — {detail}" if detail else ""))


def png_size(path: pathlib.Path) -> tuple[int, int] | None:
    with open(path, "rb") as fh:
        head = fh.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", head[16:24])


def h1_files():
    need = ["index.html", "og.png", "robots.txt", "sitemap.xml", "manifest.webmanifest",
            "assets/app.css", "assets/app.js", "assets/favicon.svg", "assets/apple-touch-icon.png",
            "data/jokbo.json", "README.md", "LICENSE", "skill/SKILL.md"]
    missing = [f for f in need if not (ROOT / f).exists()]
    if missing:
        bad("H1", "필수 파일", ",".join(missing))
    else:
        ok("H1", "필수 파일", f"{len(need)}개")

    html = (ROOT / "index.html").read_text(encoding="utf-8")
    meta_need = ['property="og:image"', 'property="og:image:width"', 'property="og:image:height"',
                 'rel="canonical"', 'property="og:url"', 'rel="apple-touch-icon"', 'rel="icon"',
                 'name="viewport"']
    missing_meta = [m for m in meta_need if m not in html]
    if missing_meta:
        bad("H1", "발행 메타", ",".join(missing_meta))
    else:
        ok("H1", "발행 메타", "og·canonical·아이콘·viewport")

    size = png_size(ROOT / "og.png")
    if size == (1200, 630):
        ok("H1", "공유 카드 크기", "1200×630")
    else:
        bad("H1", "공유 카드 크기", str(size))

    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    if "<urlset" in sitemap and "jokbo-tree-viewer" in sitemap:
        ok("H1", "sitemap", "URL 1건")
    else:
        bad("H1", "sitemap", "형식 오류")


def h2_data():
    doc = json.loads((ROOT / "data/jokbo.json").read_text(encoding="utf-8"))
    persons = doc["persons"]
    by_id = {p["id"]: p for p in persons}
    problems = []

    if len(persons) != doc["meta"]["records"]:
        problems.append("meta.records 불일치")
    if len(by_id) != len(persons):
        problems.append("중복 id")
    for p in persons:
        for key in ("id", "name", "hanja", "gen", "type", "father", "children"):
            if key not in p:
                problems.append(f"필드 누락 {key} id={p.get('id')}")
        f = p["father"]
        if f is not None:
            if f not in by_id:
                problems.append(f"없는 아버지 id={p['id']}")
            elif by_id[f]["gen"] != p["gen"] - 1:
                problems.append(f"세대 불일치 id={p['id']}")
            elif p["id"] not in by_id[f]["children"]:
                problems.append(f"자녀 목록 누락 id={p['id']}")
        for c in p["children"]:
            if c not in by_id or by_id[c]["father"] != p["id"]:
                problems.append(f"자녀 역참조 오류 id={p['id']}")
        if p.get("pair") is not None:
            q = by_id.get(p["pair"])
            if not q or q.get("pair") != p["id"]:
                problems.append(f"출계 짝 비대칭 id={p['id']}")

    roots = [p for p in persons if p["father"] is None]
    if len(roots) != 1:
        problems.append(f"시조 {len(roots)}명")
    # 후손 수는 자녀 수의 합과 같아야 한다
    for p in persons:
        expect = sum(1 + by_id[c]["desc"] for c in p["children"])
        if p["desc"] != expect:
            problems.append(f"후손 수 오류 id={p['id']}")

    if problems:
        bad("H2", "데이터 무결성", "; ".join(problems[:4]) + (f" 외 {len(problems)-4}" if len(problems) > 4 else ""))
    else:
        ok("H2", "데이터 무결성", f"{len(persons):,}명 · 시조 1 · 부자·자녀·짝 정합")

    st = doc["stats"]
    if st["records"] == len(persons) and sum(g["count"] for g in st["byGeneration"]) == len(persons):
        ok("H2", "통계 정합", f"{st['generations']}세대 · {len(st['byBranch'])}파")
    else:
        bad("H2", "통계 정합", "stats 합계 불일치")


def h3_privacy():
    proc = subprocess.run([sys.executable, str(ROOT / "scripts" / "pii_scan.py")],
                          capture_output=True, text=True)
    last = (proc.stdout.strip().splitlines() or [""])[-1]
    if proc.returncode == 0:
        ok("H3", "비식별·비밀값", last)
    else:
        bad("H3", "비식별·비밀값", last or proc.stderr[-200:])


def h4_tests():
    proc = subprocess.run([sys.executable, "-m", "pytest"], cwd=ROOT, capture_output=True, text=True)
    m = re.search(r"(\d+) passed", proc.stdout)
    if proc.returncode == 0 and m:
        ok("H4", "단위 테스트", f"{m.group(1)} passed")
    else:
        bad("H4", "단위 테스트", " ".join(proc.stdout.strip().splitlines()[-3:])[:160])


def h5_e2e():
    proc = subprocess.run([sys.executable, str(ROOT / "scripts" / "e2e_check.py")],
                          cwd=ROOT, capture_output=True, text=True, timeout=600)
    m = re.search(r"(\d+)/(\d+) 통과", proc.stdout)
    if proc.returncode == 0 and m:
        ok("H5", "화면 실조작", f"{m.group(1)}/{m.group(2)}")
    else:
        bad("H5", "화면 실조작", (m.group(0) if m else proc.stderr.strip()[-200:]))


def h6_audit():
    files = sorted(glob.glob(str(ROOT / "reports" / "d17" / "*.json")))
    if not files:
        bad("H6", "디자인 감사", "리포트 없음 (scripts/audit_local.sh 실행)")
        return
    latest = max(files, key=os.path.getmtime)
    doc = json.loads(pathlib.Path(latest).read_text(encoding="utf-8"))
    site = doc["sites"][0]
    score = site["score"]["total"]
    gate = site.get("gate", {})
    if score >= 97 and gate.get("ok"):
        ok("H6", "디자인 감사", f"{score} {site['score']['grade']} · 게이트 OK · {pathlib.Path(latest).name}")
    else:
        bad("H6", "디자인 감사", f"{score} · 게이트 실패 {gate.get('failed', 0)}")


def h7_external():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    css = (ROOT / "assets" / "app.css").read_text(encoding="utf-8")
    js = (ROOT / "assets" / "app.js").read_text(encoding="utf-8")
    srcs = re.findall(r'(?:src|href)="(https?://[^"]+)"', html)
    allowed = ("https://changgi.archives.ai.kr/hub/hub-nav.js",)
    external = [s for s in srcs if s not in allowed and not s.startswith("https://github.com/")
                and not s.startswith("https://changgi.")]
    fonts = re.findall(r"@import|fonts\\.googleapis|cdn\\.", css + js)
    if external or fonts:
        bad("H7", "외부 의존", ",".join(external[:3] + fonts[:3]))
    else:
        ok("H7", "외부 의존", "라이브러리 0 · 허브 내비 1")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--with-e2e", action="store_true")
    ap.add_argument("--with-audit", action="store_true")
    ap.add_argument("--json", default="")
    args = ap.parse_args()

    print("족보 트리 뷰어 — 출시 전 점검")
    h1_files()
    h2_data()
    h3_privacy()
    h4_tests()
    h7_external()
    if args.with_audit:
        h6_audit()
    if args.with_e2e:
        h5_e2e()

    passed = sum(1 for _, _, good, _ in PB if good)
    print(f"\n{passed}/{len(PB)} 통과")
    if args.json:
        pathlib.Path(args.json).write_text(
            json.dumps([{"key": k, "name": n, "ok": g, "detail": d} for k, n, g, d in PB],
                       ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if passed == len(PB) else 1


if __name__ == "__main__":
    raise SystemExit(main())
