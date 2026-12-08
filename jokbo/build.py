"""인물 레코드 → 계보 트리.

족보 CD의 DBF 레코드(또는 같은 모양의 합성 레코드)를 받아 부자 관계·출계
짝·후손 수를 계산하고, 화면이 바로 쓰는 JSON 한 덩어리로 만든다.

레코드에서 읽는 칸 (원본 CD의 칸 이름을 그대로 쓴다)
  JASIN_CODE 자신 코드 · BU_CODE 아버지 코드 · NAME 한글 이름 · HNAME 한자
  SEA1 세 · JA_SUN 출생순 · PA 파 · KWEON 권 · PAGE 쪽 · PDFPAGE PDF 쪽
  DAN 단 · KWANGAE 男/女 · SANGSAE1 한글 독음 메모 · SANGSAE2 한자 원문 메모

원문 메모에서 자동으로 뽑는 것: 字·號·생몰년·배우자·生父(출계 표시).
자동 추출값은 '참고용'이며, 확인이 필요한 줄은 checks 로 따로 모은다.
"""
from __future__ import annotations

import collections
import csv
import io
import json
import re
from typing import Iterable

from . import reading
from .dbf import rtf_to_text

TYPE_LABEL = {
    "son": "아들",
    "daughter": "딸",
    "inlaw": "딸(사위 이름으로 기재)",
    "out": "아들(출계 기록)",
}

FIELDS = ("JASIN_CODE", "BU_CODE", "NAME", "HNAME", "SEA1", "JA_SUN", "PA",
          "KWEON", "PAGE", "PDFPAGE", "DAN", "KWANGAE", "SANGSAE1", "SANGSAE2")


def _int(value, default: int = 0) -> int:
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return default


def as_text(value) -> str:
    """메모 칸은 바이트(RTF)일 수도, 이미 풀린 문자열일 수도 있다."""
    if value is None:
        return ""
    if isinstance(value, bytes):
        return rtf_to_text(value)
    text = str(value)
    return rtf_to_text(text.encode("latin-1", "replace")) if text.startswith("{\\rtf") else text


# ── 원문 메모 해석 ───────────────────────────────────────────────────────────
def parse_memo(memo_hanja: str) -> tuple[str, dict]:
    """한자 원문 메모 → (머리줄, {ja, ho, by, dy, sp})."""
    lines = [ln for ln in (memo_hanja or "").split("\n")]
    head = lines[0].strip() if lines else ""
    body = lines[1:]
    cut = len(body)
    for i, line in enumerate(body):
        if line.lstrip(" 　").startswith(("配", "夫")):
            cut = i
            break
    main = "\n".join(body[:cut])
    flat = re.sub(r"[\s　]+", " ", main)
    out: dict = {}

    m = re.search(r"(?<![名文])字\s?([^\s　號]{1,4})", flat)
    if m and reading.is_name_hanja(m.group(1)):
        out["ja"] = m.group(1)
    m = re.search(r"(?<!又)號\s?([^\s　字]{1,6})", flat)
    if m and reading.is_name_hanja(m.group(1)):
        out["ho"] = m.group(1)

    years = reading.years_in(flat)
    for key, stop, mark in (("by", "卒", "生"), ("dy", "生", "卒")):
        for start, end, value in years:
            tail = flat[end:end + 18]
            k = tail.find(mark)
            if k < 0 or stop in tail[:k] or "年" in tail[:k]:
                continue
            if 900 <= value <= 2100:
                out[key] = value
                break

    spouses: list[str] = []
    for line in body[cut:]:
        s = line.lstrip(" 　")
        if s.startswith(("配", "夫")):
            token = re.split(r"[\s　]+|父", s[1:].strip(" 　"))[0]
            if token:
                spouses.append(token)
        elif re.match(r"^\s*(휘|자는|배위|生父는|시조)", line):
            break
    if spouses:
        out["sp"] = spouses
    return head, out


def birth_father(memo: str, memo_ko: str = "") -> tuple[str | None, str | None]:
    """메모의 生父 표기 (한자, 한글)."""
    m = re.search(r"生父[\s　]*([^\s　]{1,4})", memo or "")
    k = re.search(r"생부[\s　]*([^\s　]{1,4})", memo_ko or "")
    return (m.group(1) if m else None, k.group(1) if k else None)


def note_of(head: str) -> str:
    """머리줄 끝의 [ … ] 주기(註記)."""
    m = re.match(r"^\S+\s+.+?[\(\[].*?[\)\]](.*)$", head)
    if not m:
        return ""
    return re.sub(r"〔[0-9A-F]{3,6}〕|[=/^]", "", m.group(1)).strip()


# ── 레코드 → 인물 ────────────────────────────────────────────────────────────
def persons_from_records(records: Iterable[dict]) -> list[dict]:
    records = list(records)
    persons: list[dict] = []
    index: dict[str, int] = {}

    for i, rec in enumerate(records):
        code = str(rec.get("JASIN_CODE", i)).strip() or str(i)
        index[code] = i

    for i, rec in enumerate(records):
        memo = as_text(rec.get("SANGSAE2"))
        memo_ko = as_text(rec.get("SANGSAE1")).replace("\r", "").strip()
        head, parsed = parse_memo(memo)
        note = note_of(head)
        hanja = (rec.get("HNAME") or "").strip()
        female = (rec.get("KWANGAE") or "").strip() == "女"
        bracket = "[" in head
        if female:
            kind = "inlaw" if bracket else "daughter"
        else:
            kind = "out" if (bracket or re.search(r"出爲|爲.{0,10}后", note)) else "son"
        if i == 0:
            kind = "son"

        father_code = str(rec.get("BU_CODE", "")).strip()
        person = {
            "id": i,
            "code": str(rec.get("JASIN_CODE", i)).strip(),
            "name": (rec.get("NAME") or "").strip(),
            "hanja": hanja,
            "gen": max(1, _int(rec.get("SEA1"), 1)),
            "sex": "F" if female else "M",
            "type": kind,
            "father": index.get(father_code) if father_code in index and father_code != str(rec.get("JASIN_CODE", i)) else None,
            "order": _int(rec.get("JA_SUN"), 0),
            "branch": (rec.get("PA") or "").strip(),
            "vol": _int(rec.get("KWEON"), 0),
            "page": _int(rec.get("PAGE"), 0),
            "pdfPage": _int(rec.get("PDFPAGE"), 0),
            "row": _int(rec.get("DAN"), 0),
            "rare": bool(hanja) and reading.has_hangul(hanja),
            "note": note,
            "memo": "\n".join(memo.split("\n")[1:]).strip(),
            "memoKo": "\n".join(memo_ko.split("\n")[1:]).strip(),
            "children": [],
        }
        person.update(parsed)
        persons.append(person)

    link_children(persons)
    pair_adoptions(persons)
    count_descendants(persons)
    return persons


def link_children(persons: list[dict]) -> None:
    for p in persons:
        p["children"] = []
    roots = []
    for p in persons:
        father = p.get("father")
        if father is None or father == p["id"]:
            p["father"] = None
            roots.append(p["id"])
        else:
            persons[father]["children"].append(p["id"])
    for p in persons:
        p["children"].sort(key=lambda c: (persons[c]["order"], c))
    return roots


def pair_adoptions(persons: list[dict]) -> int:
    """出系(출계)·入后(입후)로 같은 사람이 두 번 실린 기록을 서로 잇는다."""
    by_name: dict[tuple[str, int], list[int]] = collections.defaultdict(list)
    for p in persons:
        if p["sex"] == "M" and p["hanja"]:
            by_name[(p["hanja"], p["gen"])].append(p["id"])

    linked = 0
    for p in persons:
        bf, bf_ko = birth_father(p.get("memo", ""), p.get("memoKo", ""))
        if not bf or p["type"] == "out" or p["father"] is None:
            continue
        p["adopted"] = True
        p["birthFather"] = bf
        cands = [q for q in by_name[(p["hanja"], p["gen"])]
                 if q != p["id"] and persons[q]["father"] != p["father"] and "pair" not in persons[q]]

        def father_matches(qid: int) -> bool:
            f = persons[persons[qid]["father"]]
            if bf.startswith(f["hanja"]):
                return True
            if not bf_ko:
                return False
            # 한글 生父 표기는 성을 빼고 적기도 하고 넣기도 한다 — 양끝을 모두 본다
            name, birth = reading.dueum(f["name"]), reading.dueum(bf_ko)
            return name.startswith(birth) or name.endswith(birth)

        hits = [q for q in cands if father_matches(q)]
        if len(hits) > 1:
            hits = [q for q in hits if persons[q]["type"] == "out"] or hits
        if len(hits) == 1:
            q = hits[0]
            persons[q]["pair"] = p["id"]
            p["pair"] = q
            persons[q]["type"] = "out"
            linked += 1

    for q in persons:
        if q["type"] != "out" or "pair" in q or not q["hanja"] or q["father"] is None:
            continue
        cands = [p for p in by_name[(q["hanja"], q["gen"])]
                 if p != q["id"] and persons[p]["type"] != "out" and "pair" not in persons[p]
                 and persons[p]["father"] != q["father"]]
        hits = [p for p in cands if q["note"] and persons[persons[p]["father"]]["hanja"] in q["note"]]
        if len(hits) == 1:
            p = persons[hits[0]]
            q["pair"] = p["id"]
            p["pair"] = q["id"]
            p["adopted"] = True
            p.setdefault("birthFather", persons[q["father"]]["hanja"])
            linked += 1
    return linked


def count_descendants(persons: list[dict]) -> None:
    order = sorted(range(len(persons)), key=lambda i: persons[i]["gen"])
    for i in reversed(order):
        p = persons[i]
        p["desc"] = sum(1 + persons[c]["desc"] for c in p["children"])


# ── 확인이 필요한 줄 ─────────────────────────────────────────────────────────
def collect_checks(persons: list[dict]) -> list[dict]:
    checks: list[dict] = []
    for p in persons:
        if p["type"] == "out" and "pair" not in p:
            checks.append({"kind": "출계 기록의 짝(양가 쪽 기록)을 찾지 못함", "id": p["id"],
                           "msg": p["note"] or "出系"})
        if p.get("adopted") and "pair" not in p:
            checks.append({"kind": "입후 기록의 짝(생가 쪽 기록)을 찾지 못함", "id": p["id"],
                           "msg": "生父 " + str(p.get("birthFather", ""))})
        father = persons[p["father"]] if p["father"] is not None else None
        if father and "by" in p and "by" in father and not p.get("adopted"):
            gap = p["by"] - father["by"]
            if not 12 <= gap <= 75:
                checks.append({"kind": "아버지와 생년 차이가 부자연스러움", "id": p["id"],
                               "msg": f"본인 {p['by']}년생 · 아버지 {father['hanja']} {father['by']}년생 (차이 {gap}년)"})
        if p["rare"]:
            checks.append({"kind": "이름에 표준 밖 벽자가 있어 DB가 한글 음으로 적음", "id": p["id"],
                           "msg": f"한자 칸 '{p['hanja']}' — 원문 확인 필요"})
        if not p["hanja"]:
            checks.append({"kind": "한자 이름 없음", "id": p["id"], "msg": p["name"]})
        if p["father"] is None and p["gen"] > 1:
            checks.append({"kind": "세대가 1세가 아닌데 아버지 기록이 없음", "id": p["id"],
                           "msg": f"{p['gen']}세 · {p['branch']}"})
    return checks


# ── 통계·내보내기 ────────────────────────────────────────────────────────────
def summarize(persons: list[dict]) -> dict:
    gens = collections.Counter(p["gen"] for p in persons)
    branches = collections.Counter(p["branch"] or "(미기재)" for p in persons)
    types = collections.Counter(p["type"] for p in persons)
    bys = [p["by"] for p in persons if "by" in p]
    dys = [p["dy"] for p in persons if "dy" in p]
    return {
        "records": len(persons),
        "generations": max((p["gen"] for p in persons), default=0),
        "males": sum(1 for p in persons if p["sex"] == "M"),
        "females": sum(1 for p in persons if p["sex"] == "F"),
        "types": dict(types),
        "byGeneration": [{"gen": g, "count": gens[g]} for g in sorted(gens)],
        "byBranch": [{"branch": b, "count": c} for b, c in branches.most_common()],
        "birthRange": [min(bys), max(bys)] if bys else None,
        "deathRange": [min(dys), max(dys)] if dys else None,
        "withBirth": len(bys),
        "withDeath": len(dys),
        "withJa": sum(1 for p in persons if p.get("ja")),
        "withHo": sum(1 for p in persons if p.get("ho")),
        "withSpouse": sum(1 for p in persons if p.get("sp")),
        "rare": sum(1 for p in persons if p["rare"]),
        "pairs": sum(1 for p in persons if "pair" in p) // 2,
        "adopted": sum(1 for p in persons if p.get("adopted")),
    }


def to_outline(persons: list[dict]) -> str:
    mark = {"son": "子", "daughter": "女", "inlaw": "女(壻)", "out": "子(出系)"}
    lines: list[str] = []
    stack = [i for i in range(len(persons) - 1, -1, -1) if persons[i]["father"] is None]
    while stack:
        idx = stack.pop()
        p = persons[idx]
        years = f" {p.get('by', '')}~{p.get('dy', '')}" if ("by" in p or "dy" in p) else ""
        extra = f" ←生父 {p['birthFather']}" if p.get("adopted") else ""
        lines.append(f"{'  ' * (p['gen'] - 1)}{p['gen']}세 {mark[p['type']]} "
                     f"{p['hanja']}({p['name']}){years}{extra}  [{p['vol']}권 {p['page']}쪽]")
        stack.extend(reversed(p["children"]))
    return "\n".join(lines) + "\n"


def to_csv(persons: list[dict]) -> str:
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["id", "세", "이름", "한자", "성별", "구분", "아버지id", "아버지", "아버지한자",
                "출생순", "파", "생년", "몰년", "자", "호", "배우자", "출계·입후 짝id", "生父",
                "후손기록수", "자녀수", "권", "쪽", "PDF쪽", "단", "주기", "원문"])
    for p in persons:
        f = persons[p["father"]] if p["father"] is not None else None
        w.writerow([p["id"], p["gen"], p["name"], p["hanja"], "여" if p["sex"] == "F" else "남",
                    TYPE_LABEL[p["type"]],
                    "" if f is None else f["id"], "" if f is None else f["name"],
                    "" if f is None else f["hanja"], p["order"], p["branch"],
                    p.get("by", ""), p.get("dy", ""), p.get("ja", ""), p.get("ho", ""),
                    " / ".join(p.get("sp", [])), p.get("pair", ""), p.get("birthFather", ""),
                    p["desc"], len(p["children"]), p["vol"], p["page"], p["pdfPage"], p["row"],
                    p["note"], p["memo"].replace("\n", " ⏎ ")])
    return buf.getvalue()


def build_document(persons: list[dict], meta: dict) -> dict:
    """화면이 fetch 하는 JSON 한 덩어리."""
    return {
        "meta": meta,
        "stats": summarize(persons),
        "checks": collect_checks(persons),
        "persons": persons,
    }


def dumps(document: dict) -> str:
    return json.dumps(document, ensure_ascii=False, separators=(",", ":"))
