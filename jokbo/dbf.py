"""dBASE 계열 .DBF/.DBT 읽기 — 표준 라이브러리만 사용한다.

족보 CD에는 흔히 dBASE 7 형식의 인물 DB(`fixdb.DBF`)와 메모 파일
(`fixdb.DBT`)이 들어 있다. 메모 칸에는 RTF로 감싼 한자 원문이 들어 있어
제어어를 걷어 내고 CP949로 풀어야 읽을 수 있다.

이 모듈이 다루는 범위
  · 헤더: 레코드 수·헤더 길이·레코드 길이
  · 필드 서술자: 32바이트(표준 dBASE III~7) / 48바이트(일부 dBASE 7 배포본)
    — 헤더 길이와 맞는 쪽을 자동으로 고른다
  · 문자 필드: CP949, 표준 밖 코드는 〔C9A1〕처럼 코드로 남긴다
  · 메모 필드: .DBT 블록(머리 `FF FF 08 00` + 4바이트 길이) → RTF 해제

원본 데이터는 저장소에 넣지 않는다. 테스트는 합성 DBF(`jokbo.dbfwrite`)로
직접 만들어 검증한다.
"""
from __future__ import annotations

import os
import re
import struct
import unicodedata
from dataclasses import dataclass, field
from typing import Iterator

MEMO_MAGIC = b"\xff\xff\x08\x00"

# 원본에서 벽자(僻字)로 남던 사용자정의 영역 선두 바이트
CUSTOM_LEAD = (0xFE, 0xC9)


class DbfError(RuntimeError):
    """DBF 구조를 읽을 수 없을 때."""


def decode_cp949(raw: bytes) -> str:
    """CP949로 풀되, 표준 밖 2바이트는 〔C9A1〕 형태로 남긴다."""
    out: list[str] = []
    i, n = 0, len(raw)
    while i < n:
        byte = raw[i]
        if byte < 0x80:
            out.append(chr(byte))
            i += 1
            continue
        pair = raw[i:i + 2]
        if len(pair) == 2 and byte in CUSTOM_LEAD and 0xA1 <= pair[1] <= 0xFE:
            out.append("〔%02X%02X〕" % (pair[0], pair[1]))
            i += 2
            continue
        try:
            out.append(pair.decode("cp949"))
            i += 2
        except UnicodeDecodeError:
            out.append("〔%02X〕" % byte)
            i += 1
    return "".join(out)


def rtf_to_text(raw: bytes) -> str:
    """RTF 메모를 본문만 남긴다. RTF가 아니면 CP949로 바로 푼다."""
    if not raw:
        return ""
    try:
        s = raw.decode("latin-1")
    except UnicodeDecodeError:  # pragma: no cover - latin-1은 실패하지 않는다
        return decode_cp949(raw)
    if not s.lstrip().startswith("{\\rtf"):
        return decode_cp949(raw)

    s = re.sub(r"\{\\fonttbl.*?\}\}", "", s, flags=re.S)
    s = re.sub(r"\{\\colortbl.*?\}", "", s, flags=re.S)
    s = re.sub(r"\{\\\*\\generator.*?\}", "", s, flags=re.S)

    out = bytearray()
    i, n = 0, len(s)
    while i < n:
        c = s[i]
        if c == "\\":
            nxt = s[i + 1:i + 2]
            if nxt == "'":  # \'hh — 코드페이지 바이트
                try:
                    out.append(int(s[i + 2:i + 4], 16))
                except ValueError:
                    pass
                i += 4
                continue
            if nxt in ("\\", "{", "}"):
                out += nxt.encode("latin-1")
                i += 2
                continue
            m = re.match(r"\\([a-zA-Z]+)(-?\d+)? ?", s[i:])
            if m:
                word = m.group(1)
                if word in ("par", "line"):
                    out += b"\n"
                elif word == "tab":
                    out += b"\t"
                i += m.end()
                continue
            i += 2
            continue
        if c in "{}\r\n":
            i += 1
            continue
        out += c.encode("latin-1", "replace")
        i += 1
    return decode_cp949(bytes(out)).strip("\n\x00 ")


@dataclass
class DbfTable:
    """읽어 들인 표."""

    fields: list[tuple[str, str, int]]           # (이름, 형, 길이)
    records: list[dict[str, str]] = field(default_factory=list)
    descriptor_size: int = 32
    encoding_notes: list[str] = field(default_factory=list)

    @property
    def field_names(self) -> list[str]:
        return [f[0] for f in self.fields]

    def __len__(self) -> int:
        return len(self.records)

    def __iter__(self) -> Iterator[dict[str, str]]:
        return iter(self.records)


def _read_memo_pool(path: str) -> tuple[bytes, int]:
    """메모 파일 전체와 블록 크기. 블록 n은 파일 안 n*블록크기에서 시작한다."""
    with open(path, "rb") as fh:
        pool = fh.read()
    if len(pool) < 22:
        return pool, 512
    be = struct.unpack(">H", pool[20:22])[0]
    le = struct.unpack("<H", pool[20:22])[0]
    for size in (be, le):
        if size and (16 <= size <= 65536) and size % 16 == 0:
            return pool, size
    return pool, 512


def _memo(pool: bytes, block_size: int, index: int) -> bytes:
    if not pool or block_size <= 0:
        return b""
    start = index * block_size
    chunk = pool[start:start + block_size]
    if len(chunk) < 8 or chunk[:4] != MEMO_MAGIC:
        # dBase IV는 머리 없이 텍스트만 두기도 한다 — 그 경우 블록 전체를 쓴다
        text = chunk.split(b"\x00", 1)[0]
        return text if chunk and chunk[:1] not in (b"\xff",) else b""
    length = struct.unpack("<I", chunk[4:8])[0]
    if length < 8 or length > block_size * 4096:
        return b""
    start += 8
    return pool[start:start + (length - 8)]


def _guess_descriptor_size(head: bytes, header_len: int) -> int:
    """헤더 길이와 종료 표시(0x0D) 위치가 맞는 서술자 크기를 고른다.

    표준 dBASE는 32바이트, 일부 dBASE 7 배포본은 48바이트 서술자를 쓴다.
    숫자만 보고 고르면 우연히 둘 다 맞을 수 있어, 실제 종료 바이트 위치를 본다.
    """
    for size in (32, 48):
        pos = 32
        ok = True
        while pos + size <= len(head):
            if head[pos:pos + 1] in (b"\x0d", b"\x00"):
                break
            ftype = head[pos + 11:pos + 12]
            flen = head[pos + 16] if pos + 16 < len(head) else 0
            if not ftype.isalpha() or flen == 0:
                ok = False
                break
            pos += size
        if ok and head[pos:pos + 1] == b"\x0d" and pos + 1 == header_len:
            return size
    return 32


def read_dbf(path: str, table_name: str | None = None) -> DbfTable:
    """DBF를 읽어 필드와 레코드를 돌려준다. 메모는 .DBT에서 가져온다."""
    if not os.path.exists(path):
        raise DbfError(f"파일이 없습니다: {path}")

    with open(path, "rb") as fh:
        header = fh.read(32)
        if len(header) < 32:
            raise DbfError("헤더가 32바이트보다 짧습니다.")
        nrec = struct.unpack("<I", header[4:8])[0]
        header_len = struct.unpack("<H", header[8:10])[0]
        record_len = struct.unpack("<H", header[10:12])[0]

        head = header + fh.read(max(0, header_len - 32))
        desc_size = _guess_descriptor_size(head, header_len)
        fields: list[tuple[str, str, int]] = []
        fh.seek(32)
        while True:
            desc = fh.read(desc_size)
            if len(desc) < desc_size or desc[0:1] in (b"\x0d", b"\x00"):
                break
            name = desc[:11].split(b"\x00", 1)[0].decode("ascii", "replace").strip()
            ftype = chr(desc[11])
            flen = desc[16]
            if name:
                fields.append((name, ftype, flen))
        fh.seek(header_len)
        raw = fh.read(record_len * nrec)

    memo_pool, block_size = b"", 512
    memo_path = os.path.splitext(path)[0] + ".DBT"
    if not os.path.exists(memo_path):
        alt = os.path.splitext(path)[0] + ".dbt"
        memo_path = alt if os.path.exists(alt) else ""
    if memo_path:
        memo_pool, block_size = _read_memo_pool(memo_path)

    records: list[dict[str, str]] = []
    deleted = 0
    for r in range(nrec):
        chunk = raw[r * record_len:(r + 1) * record_len]
        if len(chunk) < record_len:
            break
        if chunk[:1] == b"*":
            deleted += 1
            continue
        pos = 1
        rec: dict[str, str] = {}
        for name, ftype, flen in fields:
            cell = chunk[pos:pos + flen]
            pos += flen
            if ftype == "M":
                ptr = cell.decode("ascii", "replace").strip("\x00 ")
                rec[name] = rtf_to_text(_memo(memo_pool, block_size, int(ptr))) if ptr.isdigit() else ""
            else:
                rec[name] = unicodedata.normalize("NFKC", decode_cp949(cell.split(b"\x00", 1)[0]).strip())
        records.append(rec)

    table = DbfTable(fields=fields, records=records, descriptor_size=desc_size)
    if deleted:
        table.encoding_notes.append(f"삭제 표시 레코드 {deleted}건 제외")
    if table_name:
        table.encoding_notes.append(f"표 이름: {table_name}")
    return table
