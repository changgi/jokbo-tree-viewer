"""합성 데이터 생성기 테스트 — 재현성·규모·구조."""
import collections

from jokbo import synthetic


def test_deterministic_for_same_seed():
    a, meta_a = synthetic.generate(seed=7)
    b, _ = synthetic.generate(seed=7)
    assert len(a) == len(b)
    assert a[0]["NAME"] == b[0]["NAME"]
    assert a[50]["HNAME"] == b[50]["HNAME"]


def test_different_seed_differs():
    a, _ = synthetic.generate(seed=7)
    b, _ = synthetic.generate(seed=8)
    assert [r["NAME"] for r in a[:20]] != [r["NAME"] for r in b[:20]]


def test_meta_and_structure():
    records, meta = synthetic.generate(seed=11, budget=400)
    assert meta["clan"] == "가람"
    assert meta["surname"] == "雪"
    assert "실존" not in meta["source"] or "무관" in meta["source"]
    assert len(records) == meta["records"]
    gens = [int(r["SEA1"]) for r in records]
    assert min(gens) == 1 and max(gens) >= 6
    assert records[0]["BU_CODE"] == ""
    # 부 코드는 반드시 먼저 나온 레코드를 가리킨다
    seen = set()
    for r in records:
        if r["BU_CODE"]:
            assert r["BU_CODE"] in seen
        seen.add(r["JASIN_CODE"])


def test_branches_exist_after_generation_four():
    records, _ = synthetic.generate(seed=5, budget=500)
    branches = collections.Counter(r["PA"] for r in records if int(r["SEA1"]) >= 4)
    assert branches["판사공파"] > 0
    assert sum(1 for b, c in branches.items() if b and b != "(미기재)" and c > 0) >= 2


def test_female_and_inlaw_present():
    records, _ = synthetic.generate(seed=3, budget=800)
    females = [r for r in records if r["KWANGAE"] == "女"]
    inlaws = [r for r in females if "[壻]" in r["SANGSAE2"]]
    assert females
    assert inlaws
    # 사위 기록은 성이 다르다 (雪 이 아닌 김·이·박…)
    assert any(not r["HNAME"].startswith("雪") for r in inlaws)


def test_out_and_adoption_records_present():
    records, _ = synthetic.generate(seed=2)
    outs = [r for r in records if "[出系]" in r["SANGSAE2"]]
    adopted = [r for r in records if "生父" in r["SANGSAE2"]]
    assert outs
    assert adopted
    assert len(adopted) >= 1
