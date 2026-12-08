#!/usr/bin/env python3
"""합성 족보 → data/ 산출물.

  data/jokbo.json          화면이 fetch 하는 계보 문서
  data/jokbo.csv           엑셀용 평면 목록
  data/jokbo_outline.txt   들여쓰기 계보
  data/sample_jokbo.DBF    레코드 원본(합성) — DBF 경로를 그대로 재현
  data/build_report.json   빌드 통계(비식별·품질 점검용)

사용법:  python scripts/build_data.py [--seed 20261208]
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from jokbo import build, synthetic  # noqa: E402
from jokbo.dbfwrite import write_dbf  # noqa: E402

FIELDS = [
    ("JASIN_CODE", "C", 10), ("BU_CODE", "C", 10), ("NAME", "C", 30), ("HNAME", "C", 30),
    ("SEA1", "C", 4), ("JA_SUN", "C", 4), ("PA", "C", 20), ("KWEON", "C", 4),
    ("PAGE", "C", 6), ("PDFPAGE", "C", 6), ("DAN", "C", 4), ("KWANGAE", "C", 4),
    ("SANGSAE1", "M", 10), ("SANGSAE2", "M", 10),
]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=20261208)
    ap.add_argument("--out", default="data")
    args = ap.parse_args()

    records, meta = synthetic.generate(seed=args.seed)
    persons = build.persons_from_records(records)
    document = build.build_document(persons, meta)

    out = ROOT / args.out
    out.mkdir(parents=True, exist_ok=True)
    (out / "jokbo.json").write_text(build.dumps(document), encoding="utf-8")
    (out / "jokbo.csv").write_text(build.to_csv(persons), encoding="utf-8-sig")
    (out / "jokbo_outline.txt").write_text(build.to_outline(persons), encoding="utf-8")

    # DBF 경로 재현용(합성). 300건만 넣어 파일을 가볍게 둔다.
    write_dbf(str(out / "sample_jokbo.DBF"), FIELDS, records[:300], memo_field="SANGSAE2")

    report = {
        "seed": args.seed,
        "records": len(records),
        "persons": len(persons),
        "stats": document["stats"],
        "checks": len(document["checks"]),
        "json_bytes": (out / "jokbo.json").stat().st_size,
        "csv_bytes": (out / "jokbo.csv").stat().st_size,
    }
    (out / "build_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    print("records", report["records"], "· checks", report["checks"])
    print("generations", document["stats"]["generations"], "· pairs", document["stats"]["pairs"],
          "· adopted", document["stats"]["adopted"], "· rare", document["stats"]["rare"])
    print("types", document["stats"]["types"])
    print("json", report["json_bytes"] // 1024, "KB · csv", report["csv_bytes"] // 1024, "KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
