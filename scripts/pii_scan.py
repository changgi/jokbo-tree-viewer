#!/usr/bin/env python3
"""개인정보·비밀값 점검 — 이 저장소가 공개되어도 되는지 스스로 확인한다.

검사 항목
  1. 연락처·주민번호·이메일·계좌 형태 문자열
  2. 비밀값 형태(토큰·키) 문자열
  3. 원본 족보 고유 표기(문중명·성씨)가 데이터에 남아 있는지
  4. 데이터의 인물 이름이 합성 규칙(雪 성씨 또는 사위 성씨)을 벗어나는지
  5. 실존 인물 이름 후보 목록(선택: --names 파일)과의 일치

종료코드 1이면 공개 금지. 사용법: python scripts/pii_scan.py [--names names.txt]
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", "reports", "snapshots", "node_modules", ".venv"}
TEXT_EXT = {".py", ".js", ".mjs", ".html", ".css", ".md", ".json", ".txt", ".csv", ".xml",
            ".yml", ".yaml", ".webmanifest", ".sh", ".ini", ".toml"}

PATTERNS = [
    ("휴대전화", re.compile(r"01[016-9][-\s]?\d{3,4}[-\s]?\d{4}")),
    ("주민등록번호", re.compile(r"\b\d{6}[-\s]?[1-4]\d{6}\b")),
    ("이메일", re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]{2,}\b")),
    ("계좌번호", re.compile(r"\b\d{3}-\d{2,6}-\d{4,8}\b")),
    ("AWS 키", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("GitHub 토큰", re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}")),
    ("OpenAI/Anthropic 키", re.compile(r"sk-(ant-)?[A-Za-z0-9_-]{20,}")),
    ("Slack 토큰", re.compile(r"xox[abprs]-[A-Za-z0-9-]{10,}")),
    ("Supabase JWT", re.compile(r"eyJhbGciOi[A-Za-z0-9._-]{20,}")),
    ("비밀번호 대입", re.compile(r"(?i)(password|passwd|secret|api[_-]?key)\s*[:=]\s*['\"][^'\"]{6,}['\"]")),
]

# 원본 데이터의 흔적 — 남아 있으면 안 된다
ORIGIN_MARKERS = ["은진", "恩津", "추파", "秋坡", "fixdb", "은진송씨"]

ALLOWED_SURNAMES_HANJA = {"雪", "金", "李", "朴", "鄭", "崔", "韓"}
ALLOWED_SURNAMES_KO = {"설", "김", "이", "박", "정", "최", "한"}


def iter_files():
    for path in ROOT.rglob("*"):
        if path.is_dir() or path.suffix.lower() not in TEXT_EXT:
            continue
        if any(part in SKIP_DIRS for part in path.relative_to(ROOT).parts):
            continue
        yield path


def scan_text() -> list[tuple[str, str, int, str]]:
    hits = []
    for path in iter_files():
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for label, rx in PATTERNS:
            for m in rx.finditer(text):
                line = text.count("\n", 0, m.start()) + 1
                hits.append((label, str(path.relative_to(ROOT)), line, m.group(0)[:60]))
        # 원본 문중·파 이름은 설명문(README·코드 주석)에는 남아도 되지만
        # 화면에 나가는 데이터·화면 파일에는 남으면 안 된다.
        if path.relative_to(ROOT).parts[0] in {"data", "assets"}:
            for marker in ORIGIN_MARKERS:
                if marker in text:
                    line = text.count("\n", 0, text.index(marker)) + 1
                    hits.append(("원본 표기", str(path.relative_to(ROOT)), line, marker))
    return hits


def scan_data() -> list[str]:
    problems = []
    data_path = ROOT / "data" / "jokbo.json"
    if not data_path.exists():
        return ["data/jokbo.json 없음"]
    doc = json.loads(data_path.read_text(encoding="utf-8"))
    for p in doc["persons"]:
        name, hanja = p["name"], p["hanja"]
        if not name or not hanja:
            problems.append(f"이름 없음: id={p['id']}")
            continue
        # 이름의 성씨는 한글로 확인한다 (한자 칸은 이름자만 담는다)
        if name[0] not in ALLOWED_SURNAMES_KO:
            problems.append(f"허용 밖 성씨(한글): id={p['id']} {name}")
        # 3자 이상 한자 이름은 성씨까지 적은 것이므로 성씨도 확인한다
        if len(hanja) >= 3 and hanja[0] not in ALLOWED_SURNAMES_HANJA:
            problems.append(f"허용 밖 성씨(한자): id={p['id']} {hanja}")
        if len(hanja) > 4 or not all(("\u3400" <= c <= "\u9fff") or ("\uf900" <= c <= "\ufaff")
                                     or ("가" <= c <= "힣") for c in hanja):
            problems.append(f"비정상 한자 이름: id={p['id']} {hanja}")
        if len(name) > 6:
            problems.append(f"비정상 이름 길이: id={p['id']} {name}")
    return problems


def match_names(path: pathlib.Path) -> list[str]:
    names = [ln.strip() for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    data_path = ROOT / "data" / "jokbo.json"
    doc = json.loads(data_path.read_text(encoding="utf-8"))
    found = []
    people = {p["name"] for p in doc["persons"]}
    for n in names:
        if n in people:
            found.append(n)
    return found


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--names", help="실존 인물 이름 후보 목록(한 줄에 하나)")
    args = ap.parse_args()

    text_hits = scan_text()
    data_problems = scan_data()
    name_hits = match_names(pathlib.Path(args.names)) if args.names else []

    print(f"· 검사한 텍스트 파일 {sum(1 for _ in iter_files())}개")
    if text_hits:
        print(f"· 패턴 적발 {len(text_hits)}건")
        for label, path, line, sample in text_hits[:20]:
            print(f"    [{label}] {path}:{line} — {sample}")
    else:
        print("· 연락처·주민번호·이메일·비밀값 패턴 0건")

    if data_problems:
        print(f"· 데이터 규칙 위반 {len(data_problems)}건")
        for p in data_problems[:20]:
            print("    " + p)
    else:
        print("· 데이터 인물 이름 규칙 위반 0건 (성씨·길이)")

    if name_hits:
        print(f"· 실존 인물 이름과 일치 {len(name_hits)}건")
        for n in name_hits[:10]:
            print("    " + n)
    elif args.names:
        print("· 실존 인물 이름 목록과 일치 0건")

    ok = not (text_hits or data_problems or name_hits)
    print("\n" + ("PASS — 공개 가능" if ok else "FAIL — 공개 금지"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
