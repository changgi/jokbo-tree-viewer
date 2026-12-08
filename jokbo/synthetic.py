"""합성 족보 데이터 생성기 — 실존 인물과 무관한 가상 문중.

왜 합성이어야 하나
  원본(은진송씨 추파공파보 2009 CD)에는 생존 인물의 실명·생몰년이 들어 있다.
  공개 저장소·라이브 데모에 그대로 올릴 수 없고, 일부만 가려도 남은 사람이
  특정된다. 그래서 원본의 **구조**(세대·파·출계·사위 기재·벽자·주기)는 그대로
  살리되 **사람은 전부 새로 만든다**.

설계
  · 성씨 雪(설) · 문중 「가람(嘉藍)」 — 표준 성씨 한자가 아닌 雪을 써서
    이름만 봐도 가상임을 알 수 있게 했다.
  · 세대별 항렬자(謙·泰·相·煥·圭·鎬·洙·東·燮·培·錫·永)
  · 4세에서 5개 파로 갈리고 이후 파를 이어받는다
  · 15%는 딸, 그중 일부는 사위 이름으로 기재(壻), 2%는 출계(出系) 짝 기록
  · 1.5%는 이름자에 표준 밖 벽자가 있어 한글로 대신 적힌 기록
  · 생몰년은 세대에서 역산하고, 드물게 부자 연령이 어긋난 기록을 섞는다

같은 seed 면 같은 데이터가 나온다(테스트·재현용).
"""
from __future__ import annotations

import random
from datetime import date

from .reading import reading_of

SURNAME = "雪"
SURNAME_KO = "설"
CLAN = "가람"
CLAN_HANJA = "嘉藍"

GENERATION_CHAR = ["謙", "泰", "相", "煥", "圭", "鎬", "洙", "東", "燮", "培", "錫", "永"]

MALE_CHARS = ["友", "道", "德", "性", "潤", "模", "在", "承", "鍾", "善", "仁", "義",
              "禮", "智", "信", "孝", "忠", "敏", "俊", "熙", "均", "基", "遠", "鎭",
              "洛", "淳", "根", "炳", "炫", "容", "九", "萬", "福", "元", "春", "雲",
              "鶴", "松", "石", "川", "海", "山", "星", "光", "明", "載", "鎔", "澈"]
FEMALE_CHARS = ["淑", "貞", "順", "惠", "賢", "靜", "玉", "花", "姬", "媛", "英", "子"]
RARE_TOKENS = ["뢰", "돌", "볕", "숯", "새", "별"]

BRANCHES = ["판사공파", "좌윤공파", "생원공파", "진사공파", "참봉공파"]
BRANCH_AT_GEN = 4

SPOUSE_CLANS = ["정씨", "김씨", "이씨", "박씨", "최씨", "한씨", "윤씨", "임씨", "조씨", "강씨"]
INLAW_SURNAMES = [("金", "김"), ("李", "이"), ("朴", "박"), ("鄭", "정"), ("崔", "최"), ("韓", "한")]
ROOT_YEAR = 1450
GEN_GAP = 24
BUDGET = 3200


def hanja_year(year: int) -> str:
    digits = {0: "○", 1: "一", 2: "二", 3: "三", 4: "四", 5: "五", 6: "六", 7: "七", 8: "八", 9: "九"}
    return "".join(digits[int(d)] for d in str(year))


def _memo(head: str, ja: str, ho: str, by: int | None, dy: int | None,
          spouses: list[str], extra_line: str = "") -> tuple[str, str]:
    lines = [head]
    if ja or ho:
        lines.append(" ".join(x for x in (f"字 {ja}" if ja else "", f"號 {ho}" if ho else "") if x))
    if by or dy:
        life = []
        if by:
            life.append(f"{hanja_year(by)}年生")
        if dy:
            life.append(f"{hanja_year(dy)}年卒")
        lines.append(" ".join(life))
    for sp in spouses:
        lines.append(f"配 {sp} 某官某")
    if extra_line:
        lines.append(extra_line)

    ko = [head.split("[")[0].strip()]
    if ja:
        ko.append(f"자는 {ja}")
    if ho:
        ko.append(f"호는 {ho}")
    if spouses:
        ko.append("배위는 " + ", ".join(spouses))
    return "\n".join(lines), "\n".join(ko)


def generate(seed: int = 20261208, max_gen: int = 12,
             weights: tuple[int, int, int, int] = (35, 35, 22, 8),
             budget: int = BUDGET) -> tuple[list[dict], dict]:
    """레코드 목록과 메타를 돌려준다 (DBF 칸 이름 그대로)."""
    rng = random.Random(seed)
    records: list[dict] = []
    sons_of: dict[str, int] = {}
    next_code = 1

    def add(father_idx: int | None, gen: int, branch: str, sex: str = "M") -> int:
        nonlocal next_code
        gen_char = GENERATION_CHAR[min(gen, len(GENERATION_CHAR)) - 1]
        father_code = "" if father_idx is None else records[father_idx]["JASIN_CODE"]
        order = sons_of.get(father_code, 0) + 1
        sons_of[father_code] = order

        inlaw = False
        if sex == "F" and rng.random() < 0.55:
            inlaw = True

        if sex == "M":
            given = gen_char + rng.choice(MALE_CHARS)
            rare = rng.random() < 0.015
            if rare:
                given = gen_char + rng.choice(RARE_TOKENS)
            hname = given
            name_ko = SURNAME_KO + reading_of(gen_char) + (given[1] if rare else reading_of(given[1]))
        elif inlaw:
            sur_h, sur_k = rng.choice(INLAW_SURNAMES)
            g1, g2 = rng.choice(MALE_CHARS), rng.choice(MALE_CHARS)
            hname = sur_h + g1 + g2
            name_ko = sur_k + reading_of(g1) + reading_of(g2)
        else:
            given = rng.choice(FEMALE_CHARS) + rng.choice(FEMALE_CHARS)
            hname = given
            name_ko = SURNAME_KO + reading_of(given)

        by = ROOT_YEAR + GEN_GAP * (gen - 1) + rng.randint(-3, 3) if gen > 1 else ROOT_YEAR
        lifespan = rng.randint(58, 79) if sex == "M" else rng.randint(52, 76)
        dy = by + lifespan
        has_years = rng.random() > 0.08
        ja = rng.choice(JA_POOL) if rng.random() > 0.45 else ""
        ho = CLAN if rng.random() < 0.06 else ""
        spouses = [rng.choice(SPOUSE_CLANS)] if sex == "M" and rng.random() > 0.12 else []

        out_branch = sex == "M" and gen >= 6 and rng.random() < 0.02
        head = f"{SURNAME} {hname}"
        if out_branch:
            head += f"[出系] 出爲 {rng.choice(BRANCHES)}"
        elif inlaw:
            head += "[壻]"

        memo, memo_ko = _memo(head, ja, ho,
                              by if has_years else None,
                              dy if has_years else None, spouses)

        records.append({
            "JASIN_CODE": f"{next_code:06d}",
            "BU_CODE": father_code,
            "NAME": name_ko,
            "HNAME": hname,
            "SEA1": str(gen),
            "JA_SUN": str(order),
            "PA": branch,
            "KWEON": str(1 + gen // 3),
            "PAGE": str(1 + len(records) * 3 % 640),
            "PDFPAGE": str(12 + len(records) * 3 % 640),
            "DAN": str(1 + len(records) % 4),
            "KWANGAE": "女" if (sex == "F" or inlaw) else "男",
            "SANGSAE1": memo_ko,
            "SANGSAE2": memo,
            "_out": out_branch,
            "_by": by if has_years else None,
        })
        next_code += 1
        return len(records) - 1

    gen4_seen = 0
    root = add(None, 1, "")
    queue: list[tuple[int, int, str]] = [(root, 2, "")]

    while queue and len(records) < budget:
        father_idx, gen, branch = queue.pop(0)
        if gen > max_gen:
            continue
        n_sons = rng.choices([1, 2, 3, 4], weights=list(weights))[0]
        for order in range(n_sons):
            if len(records) >= budget:
                break
            # 4세에서 파가 갈린다 — 이 세대의 아들 순서대로 파를 하나씩 맡는다
            if gen == BRANCH_AT_GEN and not branch:
                child_branch = BRANCHES[min(gen4_seen, len(BRANCHES) - 1)]
                gen4_seen += 1
            else:
                child_branch = branch
            child = add(father_idx, gen, child_branch)
            queue.append((child, gen + 1, child_branch))
        if rng.random() < 0.15 and len(records) < budget:
            add(father_idx, gen, branch, sex="F")

    # 출계 짝 기록 — 생가 쪽 [出系] 기록 + 양가 쪽 生父 표기 기록
    for birth in [r for r in records if r["_out"]]:
        father_gen = str(int(birth["SEA1"]) - 1)
        others = [x for x in records
                  if x["SEA1"] == father_gen and x["KWANGAE"] == "男" and not x["_out"]
                  and x["PA"] != birth["PA"] and x["JASIN_CODE"] != birth["BU_CODE"]]
        if not others:
            continue
        new_father = rng.choice(others)
        birth_father_hanja = next((r["HNAME"] for r in records if r["JASIN_CODE"] == birth["BU_CODE"]), "")
        birth_father_name = next((r["NAME"] for r in records if r["JASIN_CODE"] == birth["BU_CODE"]), "")
        clone = dict(birth)
        clone["JASIN_CODE"] = f"{next_code:06d}"
        next_code += 1
        clone["BU_CODE"] = new_father["JASIN_CODE"]
        clone["PA"] = new_father["PA"]
        clone["JA_SUN"] = str(90 + len(records) % 9)
        clone["_out"] = False
        clone["SANGSAE2"] = birth["SANGSAE2"].replace("[出系]", "") + f"\n生父 {birth_father_hanja}"
        clone["SANGSAE1"] = birth["SANGSAE1"] + f"\n생부 {birth_father_name}"
        records.append(clone)

    # 부자 생년이 어긋난 기록 6건 (확인 목록이 비지 않도록)
    candidates = [r for r in records if r["_by"] and r["SEA1"] != "1" and "年生" in r["SANGSAE2"]]
    for rec in rng.sample(candidates, min(6, len(candidates))):
        father_by = next((r["_by"] for r in records if r["JASIN_CODE"] == rec["BU_CODE"]), None)
        if not father_by:
            continue
        impossible = father_by + 7
        rec["SANGSAE2"] = rec["SANGSAE2"].replace(hanja_year(rec["_by"]) + "年生",
                                                  hanja_year(impossible) + "年生")
        rec["_by"] = impossible

    for rec in records:
        rec.pop("_out", None)
        rec.pop("_by", None)

    generations = max(int(r["SEA1"]) for r in records) if records else 0
    meta = {
        "title": f"{CLAN} {SURNAME_KO}씨 세보",
        "subtitle": "가상 문중 · 합성 데이터",
        "clan": CLAN,
        "clanHanja": CLAN_HANJA,
        "surname": SURNAME,
        "surnameKo": SURNAME_KO,
        "generated": date(2026, 12, 8).isoformat(),
        "seed": seed,
        "records": len(records),
        "generations": generations,
        "source": "합성 데이터 생성기(jokbo/synthetic.py) — 실존 인물·실제 족보와 무관",
        "origin": "원본 족보 CD(2009년 발간, 한 문중)의 구조만 참고하고 인물 정보는 전부 새로 만들었습니다.",
    }
    return records, meta


JA_POOL = ["공익", "경숙", "자경", "백온", "계진", "윤보", "성여", "겸지"]
