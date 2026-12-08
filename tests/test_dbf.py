"""DBF/DBT 리더 테스트 — 합성 파일을 만들고 다시 읽는다."""
import struct

import pytest

from jokbo.dbf import DbfError, decode_cp949, read_dbf, rtf_to_text
from jokbo.dbfwrite import write_dbf

FIELDS = [
    ("JASIN_CODE", "C", 8),
    ("NAME", "C", 20),
    ("SEA1", "C", 3),
    ("KWANGAE", "C", 4),
    ("SANGSAE2", "M", 10),
]


def make(tmp_path, descriptor_size=32, rows=None):
    rows = rows or [
        {"JASIN_CODE": "1", "NAME": "설겸복", "SEA1": "1", "KWANGAE": "男",
         "SANGSAE2": "雪 謙福\n字 윤보\n一四五○年生 一五○九年卒\n配 강씨"},
        {"JASIN_CODE": "2", "NAME": "설태석", "SEA1": "2", "KWANGAE": "男",
         "SANGSAE2": "雪 泰石\n一四七二年生 一五三○年卒"},
    ]
    path = tmp_path / "fixdb.DBF"
    write_dbf(str(path), FIELDS, rows, memo_field="SANGSAE2", descriptor_size=descriptor_size)
    return str(path)


def test_reads_fields_and_records(tmp_path):
    table = read_dbf(make(tmp_path))
    assert table.field_names[:3] == ["JASIN_CODE", "NAME", "SEA1"]
    assert len(table) == 2
    assert table.records[0]["NAME"] == "설겸복"
    assert table.records[1]["SEA1"] == "2"


def test_memo_is_rtf_decoded(tmp_path):
    table = read_dbf(make(tmp_path))
    memo = table.records[0]["SANGSAE2"]
    assert memo.startswith("雪 謙福")
    assert "一四五○年生" in memo
    assert "\\rtf" not in memo
    assert "配 강씨" in memo


def test_48_byte_descriptors(tmp_path):
    table = read_dbf(make(tmp_path, descriptor_size=48))
    assert table.descriptor_size == 48
    assert table.records[1]["NAME"] == "설태석"


def test_missing_file(tmp_path):
    with pytest.raises(DbfError):
        read_dbf(str(tmp_path / "nope.DBF"))


def test_deleted_record_skipped(tmp_path):
    path = make(tmp_path)
    with open(path, "rb") as fh:
        raw = bytearray(fh.read())
    header_len = struct.unpack("<H", raw[8:10])[0]
    record_len = struct.unpack("<H", raw[10:12])[0]
    raw[header_len] = ord("*")            # 첫 레코드 삭제 표시
    with open(path, "wb") as fh:
        fh.write(raw)
    table = read_dbf(path)
    assert len(table) == 1
    assert table.records[0]["NAME"] == "설태석"
    assert any("삭제" in n for n in table.encoding_notes)


def test_decode_cp949_keeps_custom_codes():
    text = decode_cp949("설".encode("cp949") + b"\xc9\xa1" + "福".encode("cp949"))
    assert text.startswith("설")
    assert "〔C9A1〕" in text
    assert text.endswith("福")


def test_rtf_plain_passthrough():
    assert rtf_to_text("그냥 글".encode("cp949")) == "그냥 글"
    assert rtf_to_text(b"") == ""


def test_rtf_strips_control_words():
    seol = "".join("\\'%02x" % b for b in "설".encode("cp949"))
    dong = "".join("\\'%02x" % b for b in "동".encode("cp949"))
    rtf = ("{\\rtf1\\ansi{\\fonttbl{\\f0 Arial;}}\\pard\\plain" + seol + "\\par" + dong + "}").encode()
    out = rtf_to_text(rtf)
    assert out.splitlines()[0] == "설"
    assert "동" in out
    assert "fonttbl" not in out
