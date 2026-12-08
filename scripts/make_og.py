#!/usr/bin/env python3
"""공유 카드(og.png 1200×630)와 아이콘을 만든다.

색·서체·문구는 화면(index.html)과 같은 값을 쓴다. 외부 이미지 없이
Pillow 로만 그리므로 재생성이 결정적이다.
"""
from __future__ import annotations

import pathlib
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)

FONT_CANDIDATES = [
    "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf",
    "/usr/share/fonts/pickle-hwp/NotoSerifCJKkr-Regular.otf",
    "/usr/share/fonts/truetype/nanum/NanumGothic.ttf",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
]

PAPER = (246, 242, 233)
CARD = (255, 253, 248)
INK = (26, 26, 23)
MUT = (87, 83, 74)
SEAL = (154, 43, 30)
JADE = (34, 88, 75)
LINE = (221, 212, 194)


def font(size: int) -> ImageFont.FreeTypeFont:
    for path in FONT_CANDIDATES:
        if pathlib.Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


def rounded(draw: ImageDraw.ImageDraw, box, r: int, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def make_og(path: pathlib.Path) -> None:
    W, H = 1200, 630
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # 종이 결: 옅은 가로 줄
    for y in range(0, H, 6):
        d.line([(0, y), (W, y)], fill=(242, 237, 227), width=1)

    # 왼쪽 강조 띠
    d.rectangle([0, 0, 10, H], fill=SEAL)

    # 머리 배지
    rounded(d, (64, 56, 104, 96), 10, SEAL)
    d.text((84, 62), "雪", font=font(26), fill=(255, 249, 240), anchor="ma")

    d.text((120, 62), "가람 설씨 세보", font=font(26), fill=INK)
    d.text((120, 96), "JOKBO TREE VIEWER", font=font(17), fill=MUT)

    # 제목
    d.text((64, 168), "3,266명의 계보를,", font=font(64), fill=INK)
    d.text((64, 244), "한 화면에서 읽습니다", font=font(64), fill=SEAL)

    d.text((66, 336), "족보 CD의 DBF를 계보 트리로 — 세대·파·출계·사위 기재까지",
           font=font(24), fill=MUT)
    d.text((66, 372), "검색 · 상세 · CSV/JSON 내보내기 · 개인정보 보호를 위한 합성 데이터",
           font=font(24), fill=MUT)

    # 통계 카드
    stats = [("3,266", "인물 기록"), ("11", "세대"), ("5", "파"), ("66", "출계 짝")]
    x = 64
    for value, label in stats:
        rounded(d, (x, 432, x + 250, 552), 14, CARD, LINE, 2)
        d.text((x + 24, 452), value, font=font(40), fill=INK)
        d.text((x + 24, 508), label, font=font(20), fill=MUT)
        x += 268

    # 오른쪽 아래: 계보 점선 모티프
    nodes = [(0, 0), (-60, 52), (60, 52), (-96, 108), (-24, 108), (24, 108), (96, 108)]
    ox, oy = 1010, 300
    for a, b in [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)]:
        d.line([(ox + nodes[a][0], oy + nodes[a][1]), (ox + nodes[b][0], oy + nodes[b][1])], fill=LINE, width=2)
    for nx, ny in nodes:
        d.ellipse([ox + nx - 7, oy + ny - 7, ox + nx + 7, oy + ny + 7], fill=JADE)

    d.text((64, 584), "합성 데이터 · 실존 인물과 무관", font=font(19), fill=JADE)
    d.text((1136, 584), "changgi.github.io/jokbo-tree-viewer", font=font(19), fill=MUT, anchor="ra")

    img.save(path, "PNG", optimize=True)


def make_icons() -> None:
    for size, name in ((180, "apple-touch-icon.png"), (32, "favicon-32.png")):
        img = Image.new("RGB", (size, size), SEAL)
        d = ImageDraw.Draw(img)
        pad = max(2, size // 14)
        d.rounded_rectangle([pad, pad, size - pad, size - pad], radius=size // 8,
                            outline=(246, 232, 220), width=max(1, size // 48))
        d.text((size / 2, size * 0.53), "雪", font=font(int(size * 0.56)),
               fill=(255, 249, 240), anchor="mm")
        img.save(ASSETS / name, "PNG", optimize=True)


if __name__ == "__main__":
    make_og(ROOT / "og.png")
    make_icons()
    print("og.png", (ROOT / "og.png").stat().st_size // 1024, "KB")
    print("icons ok")
