"""인물 레코드 → 계보 트리 테스트 (개인정보 없음: 전부 손으로 만든 합성 레코드)."""
from jokbo import build


def rec(code, name, hanja, gen, father="", **kw):
    data = {
        "JASIN_CODE": code, "BU_CODE": father, "NAME": name, "HNAME": hanja,
        "SEA1": str(gen), "JA_SUN": kw.get("order", "1"), "PA": kw.get("pa", "판사공파"),
        "KWEON": kw.get("vol", "1"), "PAGE": kw.get("page", "10"), "PDFPAGE": "20", "DAN": "1",
        "KWANGAE": kw.get("sex", "男"), "SANGSAE1": kw.get("ko", ""), "SANGSAE2": kw.get("memo", ""),
    }
    return data


def test_parse_memo_hanja_years():
    head, parsed = build.parse_memo("雪 謙福[註]\n字 윤보 號 가람\n一四五○年生 一五○九年卒\n配 강씨 某官某")
    assert head.startswith("雪 謙福")
    assert parsed["ja"] == "윤보"
    assert parsed["ho"] == "가람"
    assert parsed["by"] == 1450
    assert parsed["dy"] == 1509
    assert parsed["sp"] == ["강씨"]


def test_parse_memo_arabic_years():
    _, parsed = build.parse_memo("雪 泰石\n1498年生 1566年卒")
    assert parsed["by"] == 1498
    assert parsed["dy"] == 1566


def test_parse_memo_without_years():
    _, parsed = build.parse_memo("雪 相民\n配 정씨")
    assert "by" not in parsed and "dy" not in parsed
    assert parsed["sp"] == ["정씨"]


def test_note_of():
    assert build.note_of("雪 泰洙[出系] 出爲 좌윤공파") == "出爲 좌윤공파"
    assert build.note_of("雪 泰洙") == ""


def test_link_children_and_order():
    persons = build.persons_from_records([
        rec("1", "설겸복", "謙福", 1),
        rec("2", "설태석", "泰石", 2, "1", order="2"),
        rec("3", "설태수", "泰洙", 2, "1", order="1"),
    ])
    assert persons[0]["father"] is None
    assert persons[0]["children"] == [2, 1]      # order 1 → 2 순서
    assert persons[2]["father"] == 0


def test_types_daughter_inlaw_out():
    persons = build.persons_from_records([
        rec("1", "설겸복", "謙福", 1),
        rec("2", "설정옥", "貞玉", 2, "1", sex="女"),
        rec("3", "김상호", "金相鎬", 2, "1", sex="女", memo="雪 金相鎬[壻]\n一四五○年生"),
        rec("4", "설태석", "泰石", 2, "1", memo="雪 泰石[出系] 出爲 좌윤공파\n一四五○年生"),
    ])
    assert persons[1]["type"] == "daughter"
    assert persons[2]["type"] == "inlaw"
    assert persons[3]["type"] == "out"
    assert persons[3]["note"] == "出爲 좌윤공파"


def test_rare_flag():
    persons = build.persons_from_records([
        rec("1", "설겸뢰", "謙뢰", 1),
        rec("2", "설태석", "泰石", 1),
    ])
    assert persons[0]["rare"] is True
    assert persons[1]["rare"] is False


def test_adoption_pairing_by_hanja():
    # 생가 쪽 기록(2)은 아버지가 겸복, 양가 쪽 기록(3)은 아버지가 겸우.
    # 3의 메모에 적힌 生父 謙福 이 2의 아버지와 같으므로 둘은 같은 사람이다.
    persons = build.persons_from_records([
        rec("1", "설겸복", "謙福", 1),
        rec("2", "설태석", "泰石", 2, "1", memo="雪 泰石[出系] 出爲 좌윤공파\n一四五○年生"),
        rec("3", "설겸우", "謙友", 1),           # 입후한 집안의 아버지
        rec("4", "설태석", "泰石", 2, "3", pa="좌윤공파", memo="雪 泰石\n一四五○年生\n生父 謙福"),
    ])
    adopted = persons[3]
    assert adopted["adopted"] is True
    assert adopted["pair"] == 1
    assert persons[1]["type"] == "out"
    assert [p["id"] for p in persons if p.get("adopted")] == [3]


def test_adoption_pairing_by_hangul_birth_father():
    persons = build.persons_from_records([
        rec("1", "설겸복", "謙福", 1),
        rec("2", "설태석", "泰石", 2, "1", memo="雪 泰石[出系]\n一四五○年生"),
        rec("3", "설겸우", "謙友", 1),
        rec("4", "설태석", "泰石", 2, "3", pa="좌윤공파",
            memo="雪 泰石\n一四五○年生\n生父 겸복", ko="雪 泰石\n생부 겸복"),
    ])
    assert persons[3]["pair"] == 1


def test_unpaired_out_is_a_check():
    persons = build.persons_from_records([
        rec("1", "설겸복", "謙福", 1),
        rec("2", "설태석", "泰石", 2, "1", memo="雪 泰石[出系] 出爲 좌윤공파\n一四五○年生"),
    ])
    checks = build.collect_checks(persons)
    assert any(c["kind"].startswith("출계 기록의 짝") for c in checks)


def test_birth_gap_check():
    persons = build.persons_from_records([
        rec("1", "설겸복", "謙福", 1, memo="土\n一四五○年生"),
        rec("2", "설태석", "泰石", 2, "1", memo="雪 泰石\n一四五七年生"),
    ])
    checks = build.collect_checks(persons)
    assert any("생년 차이" in c["kind"] for c in checks)


def test_generation_without_father_is_check():
    persons = build.persons_from_records([
        rec("1", "설겸복", "謙福", 1),
        rec("2", "설태석", "泰石", 5),
    ])
    checks = build.collect_checks(persons)
    assert any(c["kind"].startswith("세대가 1세가 아닌데") for c in checks)


def test_summarize_and_exports():
    persons = build.persons_from_records([
        rec("1", "설겸복", "謙福", 1, memo="雪 謙福\n一四五○年生 一五○九年卒"),
        rec("2", "설태석", "泰石", 2, "1", memo="雪 泰石\n一四七二年生"),
        rec("3", "설정옥", "貞玉", 2, "1", sex="女"),
    ])
    stats = build.summarize(persons)
    assert stats["records"] == 3
    assert stats["generations"] == 2
    assert stats["males"] == 2 and stats["females"] == 1
    assert stats["birthRange"] == [1450, 1472]
    assert stats["withBirth"] == 2

    csv_text = build.to_csv(persons)
    assert csv_text.splitlines()[0].startswith("id,세,이름")
    assert "설겸복" in csv_text

    outline = build.to_outline(persons)
    assert outline.splitlines()[0].startswith("1세 子 謙福")
    assert "  2세 子 泰石" in outline


def test_document_shape():
    persons = build.persons_from_records([rec("1", "설겸복", "謙福", 1)])
    doc = build.build_document(persons, {"title": "가상 세보"})
    assert set(doc) == {"meta", "stats", "checks", "persons"}
    assert doc["meta"]["title"] == "가상 세보"
    assert '"title":"가상 세보"' in build.dumps(doc).replace(", ", ",")


def test_first_record_is_root_son():
    persons = build.persons_from_records([
        rec("1", "설겸복", "謙福", 1, memo="雪 謙福[壻]\n一四五○年生", sex="女"),
    ])
    assert persons[0]["type"] == "son"
    assert persons[0]["father"] is None
