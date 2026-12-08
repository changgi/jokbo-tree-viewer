"""한자 읽기·연도 표기 해석 테스트."""
import pytest

from jokbo import reading


@pytest.mark.parametrize("text,expected", [
    ("一四五○", 1450),
    ("一五一二年", None),      # 네 자리가 아니다
    ("", None),
    ("一九○○", 1900),
])
def test_hanja_year(text, expected):
    assert reading.hanja_year(text) == expected


def test_years_in_mixed():
    hits = reading.years_in("一四五○年生 一五一二年卒")
    assert [h[2] for h in hits] == [1450, 1512]
    hits2 = reading.years_in("1450年生 1512年卒")
    assert [h[2] for h in hits2] == [1450, 1512]


def test_years_ordered_by_position():
    hits = reading.years_in("配 1490年 生 1450年")
    assert [h[2] for h in hits] == [1490, 1450]


def test_cjk_and_hangul():
    assert reading.is_cjk("謙")
    assert reading.is_cjk("㵢")          # 확장 A
    assert not reading.is_cjk("가")
    assert reading.has_hangul("雪뢰")
    assert not reading.has_hangul("謙福")


def test_dueum():
    assert reading.dueum("락선") == "낙선"
    assert reading.dueum("리순") == "이순"
    assert reading.dueum("설") == "설"


def test_reading_of_known_and_unknown():
    assert reading.reading_of("謙福") == "겸복"
    assert "·" in reading.reading_of("謙㵢")
    assert reading.known_reading("謙福")
    assert not reading.known_reading("謙㵢")


def test_is_name_hanja():
    assert reading.is_name_hanja("謙福")
    assert reading.is_name_hanja("겸복")
    assert not reading.is_name_hanja("謙 福")
    assert not reading.is_name_hanja("")
