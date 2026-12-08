"""합성 DBF/DBT 쓰기 — 테스트 픽스처와 샘플 CD 흉내내기용.

원본 족보 CD의 DBF는 저장소에 넣지 않으므로, 파이프라인을 검증하려면
같은 구조의 파일을 우리가 만들어야 한다. 이 모듈은 dBASE III/IV 호환
(32바이트 필드 서술자, CP949, .DBT 메모) 파일을 쓴다.
"""
from __future__ import annotations

import os
import struct
from datetime import date

MEMO_BLOCK = 512


def _pad(text: str, length: int, encoding: str = "cp949") -> bytes:
    raw = text.encode(encoding, "replace")[:length]
    return raw + b"\x00" * (length - len(raw))


def _rtf(hanja_text: str) -> str:
    """한자 원문을 RTF 한 덩어리로 감싼다 (실제 족보 메모와 같은 모양)."""
    body = []
    for line in hanja_text.split("\n"):
        encoded = "".join(f"\\'{b:02x}" for b in line.encode("cp949", "replace"))
        body.append(f"\\pard\\plain{encoded}\\par")
    return "{\\rtf1\\ansi\\ansicpg949{\\fonttbl{\\f0\\fnil\\fcharset129 Malgun;}}" + "".join(body) + "}"


def write_dbf(
    path: str,
    fields: list[tuple[str, str, int]],
    rows: list[dict[str, str]],
    memo_field: str | None = None,
    memo_encoding: str = "cp949",
    descriptor_size: int = 32,
) -> str:
    """DBF(+DBT)를 쓴다. fields 는 (이름, 형, 길이) 목록.

    descriptor_size=48 로 주면 일부 dBASE 7 배포본과 같은 48바이트 서술자를 쓴다
    (리더가 두 형식을 모두 알아보는지 시험할 때 쓴다).
    """
    base, ext = os.path.splitext(path)
    dbt_path = base + ".DBT"

    memo_blob = bytearray(MEMO_BLOCK)  # 0번 블록은 머리(512바이트)가 쓴다
    memo_index: dict[str, int] = {}

    def memo_pointer(text: str) -> str:
        if not text:
            return ""
        if text in memo_index:
            return str(memo_index[text])
        payload = _rtf(text).encode("latin-1", "replace")
        length = len(payload) + 8
        blocks = max(1, (length + MEMO_BLOCK - 1) // MEMO_BLOCK)
        index = len(memo_blob) // MEMO_BLOCK
        header = b"\xff\xff\x08\x00" + struct.pack("<I", length)
        chunk = header + payload + b"\x00" * (blocks * MEMO_BLOCK - length)
        memo_blob.extend(chunk)
        memo_index[text] = index
        return str(index)

    record_len = 1 + sum(f[2] for f in fields)
    header_len = 32 + descriptor_size * len(fields) + 1
    today = date.today()

    out = bytearray()
    out += bytes([0x04, today.year - 1900, today.month, today.day])
    out += struct.pack("<IHH", len(rows), header_len, record_len)
    out += b"\x00" * 20
    for name, ftype, length in fields:
        out += _pad(name, 11, "ascii")
        out += ftype.encode("ascii")
        out += b"\x00" * 4
        out += bytes([length, 0])
        out += b"\x00" * (descriptor_size - 18)
    out += b"\x0d"

    for row in rows:
        out += b" "
        for name, ftype, length in fields:
            value = row.get(name, "")
            if ftype == "M":
                out += _pad(memo_pointer(value) if name == (memo_field or name) else "", length, "ascii")
            else:
                out += _pad(str(value), length)

    with open(path, "wb") as fh:
        fh.write(bytes(out))
    with open(dbt_path, "wb") as fh:
        head = bytearray(MEMO_BLOCK)
        struct.pack_into("<I", head, 0, len(memo_blob) // MEMO_BLOCK)
        struct.pack_into(">H", head, 20, MEMO_BLOCK)
        fh.write(bytes(head))
        fh.write(bytes(memo_blob[MEMO_BLOCK:]))
    return path
