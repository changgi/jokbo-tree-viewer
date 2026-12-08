---
name: jokbo-tree-viewer
description: 족보 CD(dBASE DBF/DBT + RTF 메모)를 계보 트리 웹 화면으로 바꾸는 절차. 다른 문중 CD에 적용하거나, 데이터 생성·검증·비식별·배포를 다시 할 때 읽는다.
---

# 족보 트리 뷰어 — 적용·운영 절차

## 언제 쓰나

- 새 문중의 족보 CD를 받아 계보 열람 화면을 만들 때
- 기존 화면의 데이터 파이프라인(`jokbo/`)을 고칠 때
- 공개 저장소에 올리기 전 비식별을 확인할 때

## 절대 규칙

1. **실존 인물 데이터는 공개 저장소·공개 화면에 올리지 않는다.** 원본 CD는 로컬에만 둔다.
2. 저장소에 들어가는 `data/` 는 `scripts/build_data.py`(합성)로만 만든다.
3. 원본으로 만든 결과물을 공유해야 하면 `scripts/pii_scan.py --names` 로 실명 목록 대조까지 한다.

## 절차 A — 새 CD 한 벌을 화면으로

1. CD에서 `*.DBF`(인물)와 `*.DBT`(메모)를 찾는다. 보통 `fixdb.DBF`, `fixdb.DBT`다.
2. 칸 이름을 확인한다.
   ```bash
   python - <<'PY'
   from jokbo.dbf import read_dbf
   t = read_dbf("fixdb.DBF")
   print(t.descriptor_size, t.field_names)
   print(t.records[0])
   PY
   ```
3. `jokbo/build.py`의 `FIELDS` 근처 매핑(`JASIN_CODE`·`BU_CODE`·`NAME`·`HNAME`·`SEA1`·`PA`·
   `KWEON`·`PAGE`·`PDFPAGE`·`DAN`·`KWANGAE`·`SANGSAE1`·`SANGSAE2`)을 실제 칸 이름으로 바꾼다.
4. 만든 문서를 화면 형식으로 저장한다(README 4-(3)).
5. `python -m http.server 8080` 으로 열어 **1세대 → 최근 세대까지 5명을 무작위로 골라**
   책 쪽수와 원문을 대조한다(자동 추출은 참고값).
6. 확인 목록(`checks`)을 CSV로 내려 담당자에게 넘긴다.

## 절차 B — 데이터 파이프라인을 고칠 때

1. 고치기 전에 `python -m pytest -q` 가 모두 통과하는지 본다(기준선).
2. 새 규칙은 **테스트를 먼저** 쓴다: `tests/test_build.py` 에 손으로 만든 레코드 3~4건으로.
3. `python scripts/build_data.py --seed 20261208` 로 데이터를 다시 만들고
   `records`·`pairs`·`checks` 수가 의도대로 바뀌었는지 확인한다.
4. `python scripts/pii_scan.py` → PASS 인지 확인한다.
5. `python harness/check.py` 로 H1·H2(무결성)를 다시 본다.

## 절차 C — 화면을 고칠 때

1. 색·간격은 `assets/app.css` 의 `:root` 토큰만 바꾼다.
2. 레이아웃을 바꾸면 `bash scripts/audit_local.sh 8131 reports/d17` 로 **design-17 100.0 A+** 를
   다시 확인한다(터치 44px·대비 4.5:1·넘침 0·모션 0.3초).
3. 기능을 바꾸면 `python scripts/e2e_check.py` 의 해당 항목을 고치고 20/20 을 유지한다.
4. 화면 문구에 "합성 데이터" 표시를 지우지 않는다.

## 절차 D — 배포

1. `python scripts/make_og.py` → `og.png`(1200×630) 갱신.
2. 정적 파일만 올린다(GitHub Pages `/` 또는 Vercel prebuilt). 서버 코드는 없다.
3. 배포 후 `python scripts/audit_local.sh` 대신 라이브 URL로 감사:
   `python /workspace/scripts/design_17_audit.py https://changgi.github.io/jokbo-tree-viewer/ --out-dir reports/live --fail-on-gate`
4. `sitemap.xml`·`robots.txt` 의 URL이 실제 주소와 같은지 확인한다.

## 하지 말 것

- 원본 CD 파일·원본에서 뽑은 CSV/JSON 커밋
- 실존 인물 이름을 테스트 픽스처에 쓰기 (테스트도 합성 레코드만)
- 자동 추출값을 검증 없이 "확정"으로 표시하기
- `data/jokbo.json` 을 손으로 고치기 (생성기가 유일한 출처)
