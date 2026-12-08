# 족보 트리 뷰어 · jokbo-tree-viewer

**족보 CD의 인물 DB(DBF)를, 읽고 찾고 내보낼 수 있는 계보 트리로.**

- 라이브: <https://changgi.github.io/jokbo-tree-viewer/>
- 소스: <https://github.com/changgi/jokbo-tree-viewer>
- 시연 데이터: 가상 문중 「가람 설씨」 3,266명 · 11세대 · 5파 (전부 합성)

![계보 열람 화면](snapshots/jokbo-1920.png)

시조 한 사람에서 시작해 세대와 파로 갈라지는 계보를, 이름·한자·자(字)·호(號)로 찾고,
원문 메모와 책 권·쪽수까지 그 자리에서 확인합니다. 모든 계산은 브라우저 안에서 끝나고
데이터는 서버로 나가지 않습니다.

---

## 1. 왜 인물이 전부 합성인가

이 도구는 원래 **2009년에 발간된 한 문중의 족보 CD**(인물 1만 4천여 건, dBASE 인물 DB +
RTF 메모)를 읽기 위해 만들었습니다. 그 CD에는 **생존한 사람의 실명과 생몰년**이 들어 있습니다.

- 공개 저장소·인터넷 화면에 올릴 수 없습니다.
- 일부만 가려도 남은 조합(세대·파·배우자 성씨·생년)으로 개인이 특정됩니다.
- "연구용"이라도 배포 순간 되돌릴 수 없습니다.

그래서 이 저장소는 **구조만** 가져오고 **사람은 새로 만들었습니다**.

| 원본에서 가져온 것 | 새로 만든 것 |
| --- | --- |
| 세대(世)·출생순·파(派)·권/쪽/단 | 인물 3,266명의 이름·한자·생몰년·배우자 |
| 出系(출계)·入后(입후) 짝 구조, 壻(사위) 기재 | 성씨 雪(설)·문중 「가람(嘉藍)」 — 표준 성씨·지명이 아님 |
| 벽자(僻字)가 한글로 대체된 기록, 원문 주기 | 모든 메모 문장 |

원본 CD 파일은 이 저장소에 없습니다. 읽는 코드(`jokbo/dbf.py`)만 남겨 두었으므로,
**자기 CD를 가진 사용자는 자기 컴퓨터에서 같은 파이프라인을 돌려 자기 계보를 열람**할 수 있습니다.
결과는 로컬에만 남습니다.

비식별 점검은 `scripts/pii_scan.py`가 맡습니다 — 연락처·주민번호·이메일·비밀값 형태 0건,
인물 이름의 성씨가 허용 목록(雪·김·이·박·정·최·한) 밖이면 실패합니다.

```
$ python scripts/pii_scan.py
· 연락처·주민번호·이메일·비밀값 패턴 0건
· 데이터 인물 이름 규칙 위반 0건 (성씨·길이)
PASS — 공개 가능
```

## 2. 무엇을 하는가

| 기능 | 설명 |
| --- | --- |
| 계보 트리 | 접기·펼치기, 세대 들여쓰기, 3,266행 즉시 렌더 |
| 검색 | 이름·한자·字·號·파 — 일치 글자 강조, 조상 맥락 유지 |
| 필터 | 세대 · 파 · 구분(아들/딸/壻/출계) — 통계 막대와 연동 |
| 인물 기록 | 생몰년·자·호·배우자·아버지·파·책 쪽수, 원문(한자)·한글 독음 메모 |
| 계보 맥락 | 시조부터 이어지는 조상 경로, 자녀·출계 짝으로 이동 |
| 확인 목록 | 자동 추출이 흔들리는 줄(벽자·생년 불일치·짝 없음)을 모아 원문 대조 |
| 내보내기 | 현재 조건 그대로 CSV · JSON · 계보 개요 TXT, 인쇄용 화면 |
| 딥링크 | `#p=123` — 한 인물을 주소로 공유 |
| 키보드 | `/` 검색, `↑↓` 이동, `←→` 접기·펼치기, `Enter` 열기, `Esc` 초기화 |

## 3. 구조

```
jokbo-tree-viewer/
├── index.html                # 한 장짜리 화면 (외부 라이브러리 0)
├── assets/app.css · app.js   # 디자인 시스템 · 트리/상세/통계/내보내기
├── data/
│   ├── jokbo.json            # 화면이 읽는 계보 문서 (합성)
│   ├── jokbo.csv             # 엑셀용 평면 목록
│   ├── jokbo_outline.txt     # 들여쓰기 계보
│   └── sample_jokbo.DBF      # 레코드 원본 300건 (합성, DBF 경로 재현용)
├── jokbo/
│   ├── dbf.py                # dBASE DBF/DBT 리더 (32·48바이트 서술자, CP949, RTF)
│   ├── dbfwrite.py           # 합성 DBF/DBT 쓰기 (테스트 픽스처)
│   ├── reading.py            # 한자 숫자 연도·읽기·두음법칙
│   ├── build.py              # 메모 해석·부자 연결·출계 짝·검증 목록
│   └── synthetic.py          # 가상 문중 생성기 (seed 고정)
├── scripts/
│   ├── build_data.py         # 합성 데이터 → data/ 산출물
│   ├── pii_scan.py           # 개인정보·비밀값 점검
│   ├── e2e_check.py          # Playwright 실조작 20항목
│   ├── audit_local.sh        # 로컬 서버 + design-17 감사
│   ├── shoot_full.py         # 보고용 전체 화면 캡처
│   └── make_og.py            # 공유 카드·아이콘 (Pillow, 결정적)
├── harness/check.py          # 출시 전 점검 H1~H7
├── skill/SKILL.md            # 다른 문중 CD에 적용하는 절차
└── tests/                    # pytest 39건
```

## 4. 실행

### (1) 화면만

```bash
python -m http.server 8080        # 이 폴더에서
# → http://localhost:8080
```

`file://`로 열면 브라우저가 `fetch`를 막아 데이터를 읽지 못합니다. 로컬 서버가 필요합니다.

### (2) 데이터 다시 만들기

```bash
python scripts/build_data.py --seed 20261208
# records 3266 · checks 50
# generations 11 · pairs 66 · adopted 66 · rare 44
```

같은 seed면 같은 데이터가 나옵니다. `--seed`를 바꾸면 다른 가상 문중이 만들어집니다.

### (3) 자기 족보 CD로

```bash
# CD 안의 fixdb.DBF / fixdb.DBT 가 있는 폴더를 지정
python - <<'PY'
from jokbo.dbf import read_dbf
from jokbo import build
t = read_dbf("D:/족보/fixdb.DBF")
persons = build.persons_from_records(t.records)
doc = build.build_document(persons, {"title": "우리 문중 세보"})
open("data/jokbo.json", "w", encoding="utf-8").write(build.dumps(doc))
PY
```

기대하는 칸 이름은 `jokbo/build.py` 첫머리에 적어 두었습니다
(`JASIN_CODE`·`BU_CODE`·`NAME`·`HNAME`·`SEA1`·`PA`·`KWEON`·`PAGE`·`KWANGAE`·`SANGSAE1`·`SANGSAE2`).
CD마다 칸 이름이 다르면 `FIELDS` 근처의 이름만 바꾸면 됩니다.

## 5. 검증

```bash
python -m pytest -q                 # 39 passed
python scripts/e2e_check.py         # 20/20 (실브라우저)
python scripts/pii_scan.py          # PASS
python harness/check.py --with-e2e --with-audit
bash scripts/audit_local.sh 8131 reports/d17   # design-17
```

| 게이트 | 결과 |
| --- | --- |
| design-17 | **100.0 A+** · P0 발행 게이트 OK (1920·390) |
| 가로 넘침 | 0px / 0px |
| 콘솔·페이지 오류 | 0 |
| UI Craft | **100.0 A+** (strict, 9/9) |
| 단위 테스트 | 39 passed |
| 실조작 | 20/20 |
| 개인정보 | 패턴 0건 · 이름 규칙 위반 0건 |

## 6. 원본에서 확인한 함정

실제 족보 CD를 다루며 부딪힌 것들 — 코드에 주석과 테스트로 남겨 두었습니다.

1. **메모는 RTF**입니다. 제어어를 걷어 내지 않으면 `\par`·`\'bc\'c7`이 이름이 됩니다.
2. **필드 서술자가 32바이트인 파일과 48바이트인 파일이 섞여 있습니다.** 헤더 길이와 종료 표시
   위치를 함께 보고 판별합니다(`_guess_descriptor_size`).
3. **같은 사람이 두 번 실립니다.** 出系한 아들은 생가 쪽에 `[`로, 양가 쪽에 `生父` 표기로
   나옵니다. 한자·세대·生父로 짝을 잇고, 못 이은 줄은 확인 목록에 남깁니다.
4. **딸은 자기 이름이 아니라 사위 이름으로 실리기도 합니다.** 성이 다르면 壻로 판정합니다.
5. **벽자는 한글 음으로 대체됩니다.** 한자 칸에 한글이 섞여 있으면 원문 확인 대상입니다.
6. **연도는 한자 숫자**(一四五○年)입니다. 아라비아 숫자 표기도 함께 받습니다.

## 7. 한계

- 자동 추출값(자·호·생몰년·배우자)은 **참고값**입니다. 원문 대조 없이 인용하지 마세요.
- 트리는 한 번에 전부 DOM으로 그립니다. 1만 건을 넘으면 가상 스크롤이 필요합니다
  (`renderTree`의 `walk`만 바꾸면 됩니다).
- 생존 인물 표시·비공개 구분은 넣지 않았습니다. 실제 문중 데이터를 다룰 때는
  `build.persons_from_records` 뒤에 마스킹 단계를 하나 더 두는 것을 권합니다.
- 배우자 쪽 계보(외가·처가)는 원본 형식대로 이름만 담습니다.

## 8. 출처

- 구조 참고: 2009년 발간 족보 CD(비공개, 저장소에 없음)
- 인물·문중: `jokbo/synthetic.py`가 만든 가상 데이터
- 라이선스: MIT (© 2026 송창기)

<!-- handoff:start -->
## 이어서 분석 — 제품군 연계 (`hub-nav` · `?q=` · `?inspect=`)

이 사이트는 `hub/hub-nav.js`(제품군 **G1**)를 쓰고, 아래 형제 도구로 맥락을 넘긴다.
계보 열람 → NARA 사례 검색(같은 이름) · 고문서 판독.

| 도구 | 주소 | 넘기는 값 |
|---|---|---|
| nara-ai-project | https://nara-ai-project.archives.ai.kr/ | `?q=<인물명>` |
| archive-tools | https://archive-tools-web.archives.ai.kr/presentation/studio.html?tour=1 | `-` |

받는 쪽 규칙은 같다 — `?q=<문구>`는 120자로 자르고 제어문자를 지운 뒤 화면에는 `textContent`로만 넣는다.
검색·필터가 있는 도구는 그 문구로 바로 좁히고, 없으면 「이어받은 질의」로만 남긴다.
`?inspect=<값>`은 그 도구의 특정 구역·샘플·실험실을 바로 연다.
<!-- handoff:end -->
