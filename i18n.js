/*!
 * KO/EN bilingual switch — dictionary overlay, zero network requests. (v3)
 *
 *   <script src="i18n.js" data-theme="light" data-slot=".topbar__inner" defer></script>
 *
 * Language choice, in order:
 *   1) ?lang=ko|en
 *   2) localStorage pick of a manual toggle
 *   3) automatic: Asia/Seoul timezone or a Korean browser locale -> ko, otherwise en
 * Writes <html lang="en" data-lang="en"> so hub-nav.js follows.
 * The KO/EN control sits in the page header (data-slot) and falls back to a fixed pill.
 * Dictionary keys are Korean strings exactly as rendered; values are the English edition.
 */
(function () {
  'use strict';

  var DICT = {
")만 남겨 두었으므로, 자기 CD를 가진 사용자는 자기 컴퓨터에서 같은 파이프라인을 돌려": ") is kept, so anyone with their own CD can run the same pipeline on their own machine and",
". 성씨 雪(설)과 문중 「가람(嘉藍)」은 표준 성씨·지명이 아니며, 세대·파·출계·사위 기재·벽자·주기 같은 원본의 형식은 그대로 재현했습니다. 인물 3,266건은 모두": ". The surname 雪 (Seol) and the clan name Garam (嘉藍) are not real surnames or places, while the source formats — generation, branch, adoption, son-in-law entries, rare hanja, notes — are reproduced as they are. All 3,266 people come from",
"10세 (831명)": "Gen 10 (831 people)",
"11세 (1,662명)": "Gen 11 (1,662 people)",
"1세 (1명)": "Gen 1 (1 person)",
"1세부터 11세까지": "Gen 1 to Gen 11",
"2세 (3명)": "Gen 2 (3 people)",
"3세 (5명)": "Gen 3 (5 people)",
"4세 (12명)": "Gen 4 (12 people)",
"4세에서 갈린 다섯 파": "Five branches split at the fourth generation",
"5세": "Gen 5",
"5세 (22명)": "Gen 5 (22 people)",
"6세 (42명)": "Gen 6 (42 people)",
"7세 (95명)": "Gen 7 (95 people)",
"8세 (193명)": "Gen 8 (193 people)",
"9세 (400명)": "Gen 9 (400 people)",
"DBF에서 계보 트리까지, 읽는 도구.": "From DBF to lineage tree — a reading tool.",
"JOKBO TREE VIEWER · 족보 계보 열람기": "JOKBO TREE VIEWER · genealogy reader",
"assets/app.js — 트리·검색·상세·내보내기": "assets/app.js — tree, search, detail, export",
"data/jokbo.json — 화면이 읽는 계보 문서": "data/jokbo.json — the genealogy document the screen reads",
"fixdb.DBF·fixdb.DBT — dBASE 인물 DB와 RTF 메모": "fixdb.DBF · fixdb.DBT — dBASE person DB and RTF memos",
"jokbo/build.py — 字·號·생몰년·配·生父 해석, 부자 연결, 출계 짝": "jokbo/build.py — parses 字, 號, lifespans, 配 and 生父, links fathers and sons, pairs adoptions",
"jokbo/dbf.py — 필드 서술자·CP949·RTF 해제": "jokbo/dbf.py — field descriptors, CP949, RTF decoding",
"v1.0.0 · design-17 100.0 A+ · 인물 데이터는 합성입니다": "v1.0.0 · design-17 100.0 A+ · people are synthetic",
"© 2026 송창기 · MIT License": "© 2026 Song Chang-gi · MIT License",
"— dBASE 인물 DB와 RTF 메모": "— dBASE person DB and RTF memos",
"— 字·號·생몰년·配·生父 해석, 부자 연결, 출계 짝": "— parses 字, 號, lifespans, 配 and 生父; links fathers and sons; pairs adoptions",
"— 트리·검색·상세·내보내기": "— tree, search, detail, export",
"— 필드 서술자·CP949·RTF 해제": "— field descriptors, CP949, RTF decoding",
"— 화면이 읽는 계보 문서": "— the genealogy document the screen reads",
"雪 가람 설씨 세보": "Seol (雪) Garam clan genealogy",
"가 같은 seed로 만듭니다.": "with the same seed.",
"가 맡습니다. 연락처·주민번호·이메일 형태와 실존 인물 이름 목록이 섞여 있지 않은지 저장소 전체를 훑습니다.": ". It scans the whole repository for phone numbers, resident registration numbers, e-mail patterns and any list of real people's names.",
"가람 설씨 세보": "Garam Seol clan genealogy",
"가져오고": "takes only",
"개인정보 점검은": "The privacy check is handled by",
"검색 ·": "Search ·",
"검색 지우기": "Clear search",
"계보": "Genealogy",
"계보 JSON": "Genealogy JSON",
"계보 개요 TXT": "Genealogy overview TXT",
"계보 구조 예시": "Lineage structure example",
"계보 열람": "Reader",
"계보 열람 시작": "Start reading",
"계보 열람에서 이어가기": "Continue in the reader",
"계보 열람으로 바로 가기": "Go straight to the reader",
"계보 트리": "Lineage tree",
"구분": "Category",
"구조만": "Structure only",
"그 CD에는 생존한 사람의 실명과 생몰년이 들어 있습니다. 공개 저장소와 인터넷 화면에 그대로 올릴 수 없고, 일부만 가려도 남은 조합으로 개인이 특정됩니다.": "that CD holds the real names and lifespans of living people. It cannot be published as it is in a public repository or on the web, and masking part of it still leaves combinations that identify individuals.",
"그래서 이 저장소는": "So this repository",
"그래서 이 저장소는 구조만 가져오고 사람은 새로 만들었습니다. 성씨 雪(설)과 문중 「가람(嘉藍)」은 표준 성씨·지명이 아니며, 세대·파·출계·사위 기재·벽자·주기 같은 원본의 형식은 그대로 재현했습니다. 인물 3,266건은 모두": "So this repository takes only the structure and builds the people anew. The surname 雪 (Seol) and the clan name Garam (嘉藍) are not real surnames or places, while the source formats — generation, branch, adoption, son-in-law entries, rare hanja, notes — are reproduced as they are. All 3,266 people come from",
"기록의 범위": "What the records cover",
"내보내기는 화면의 현재 조건을 그대로 따릅니다.": "Exports follow the current conditions on screen.",
"내용": "Detail",
"데이터": "Data",
"데이터 요약": "Data summary",
"데이터·개인정보 안내": "Data & privacy",
"데이터와 개인정보": "Data and privacy",
"딸": "Daughter",
"를 열람할 수 있습니다. 결과 파일은 로컬에만 남습니다.": ". Output files stay local.",
"막대를 누르면 그 세대로 목록이 좁혀집니다.": "Press a bar to narrow the list to that generation.",
"만든 사람": "Author",
"모두 접기": "Collapse all",
"모두 펼치기": "Expand all",
"모든 구분": "All categories",
"모든 세대": "All generations",
"모든 파": "All branches",
"몰년": "Death year",
"미기재": "not recorded",
"바로가기": "Shortcuts",
"박성구": "Park Seong-gu",
"박지용": "Park Ji-yong",
"박해기": "Park Hae-gi",
"배우자 기재": "Spouse entry",
"벽자": "Rare hanja",
"벽자 KS 표준 밖 글자는 DB가 한글 음으로 대신 적습니다. 그런 줄은 원문 확인 대상입니다.": "Rare hanja: characters outside the KS standard are written by their Korean sound in the DB. Those rows are flagged for a source check.",
"벽자(僻字) 기록": "Rare hanja records",
"본문으로 건너뛰기": "Skip to content",
"빠른 필터": "Quick filters",
"사람은 새로 만들었습니다": "the people were rebuilt",
"사위 기재": "Son-in-law entry",
"사위 기재 딸이 성이 다른 사위 이름으로 실린 기록은 壻 표기로 구분하고, 딸로 셉니다.": "Son-in-law entries: a daughter recorded under a son-in-law's different surname is marked 壻 and counted as a daughter.",
"사위(壻)": "Son-in-law (壻)",
"생년": "Birth year",
"생몰년": "Lifespan",
"생몰년 원문의 한자 연도를 풀어 넣고, 부자 나이 차가 12~75년을 벗어나면 표시합니다.": "Lifespans: the hanja year in the source is converted, and father–child age gaps outside 12–75 years are flagged.",
"생원": "Saengwon",
"생원 branch (478 people)": "Saengwon branch (478 people)",
"생원공파": "Saengwon branch",
"생존한 사람의 실명과 생몰년": "the real names and lifespans of living people",
"설겸복": "Seol Gyeom-bok",
"설규뢰": "Seol Gyu-roe",
"설동볕": "Seol Dong-byeot",
"설동종": "Seol Dong-jong",
"설배돌": "Seol Bae-dol",
"설배뢰": "Seol Bae-roe",
"설배별": "Seol Bae-byeol",
"설배볕": "Seol Bae-byeot",
"설배새": "Seol Bae-sae",
"설배숯": "Seol Bae-sut",
"설상민": "Seol Sang-min",
"설상의": "Seol Sang-ui",
"설상준": "Seol Sang-jun",
"설상충": "Seol Sang-chung",
"설석근": "Seol Seok-geun",
"설석돌": "Seol Seok-dol",
"설석뢰": "Seol Seok-roe",
"설석별": "Seol Seok-byeol",
"설석볕": "Seol Seok-byeot",
"설석복": "Seol Seok-bok",
"설석새": "Seol Seok-sae",
"설석숯": "Seol Seok-sut",
"설석윤": "Seol Seok-yun",
"설섭돌": "Seol Seop-dol",
"설섭새": "Seol Seop-sae",
"설섭숯": "Seol Seop-sut",
"설수별": "Seol Su-byeol",
"설태석": "Seol Tae-seok",
"설태지": "Seol Tae-ji",
"설환광": "Seol Hwan-gwang",
"설환구": "Seol Hwan-gu",
"설환기": "Seol Hwan-gi",
"설환례": "Seol Hwan-rye",
"설환모": "Seol Hwan-mo",
"설환민": "Seol Hwan-min",
"설환승": "Seol Hwan-seung",
"설환용": "Seol Hwan-yong",
"설환운": "Seol Hwan-un",
"설환종": "Seol Hwan-jong",
"세대": "Generation",
"세대·파·이름으로 좁힌 뒤 행을 누르면, 원문 메모와 책 쪽수, 자녀와 출계 짝이 여기에 나옵니다.": "Narrow by generation, branch or name, press a row, and the original memo, page number, children and adoption pair appear here.",
"세대별 인원": "People per generation",
"세대별 인원 막대 그래프": "Bar chart of people per generation",
"세대별로 갈라지는 계보 모양": "Lineage shape branching by generation",
"세대와 파의 분포": "Distribution by generation and branch",
"소스 (GitHub)": "Source (GitHub)",
"송창기 · 기록관리 × AI": "Song Chang-gi · records × AI",
"송창기 포트폴리오 · 전시 47점": "Song Chang-gi portfolio · 47 exhibits",
"실존 인물 정보가 아닌 합성 데이터로 시연합니다": "Demo runs on synthetic data, not real people",
"아들": "Son",
"아버지와 생년 차이가 부자연스러움": "implausible father–child birth gap",
"어떻게 판정했나": "How it is judged",
"왜 인물이 합성인지, 원본을 어떻게 다루는지.": "Why the people are synthetic, and how the source is handled.",
"왼쪽에서 인물을 고르세요.": "Choose a person on the left.",
"원래 이 도구는 2009년에 발간된 한 문중의 족보 CD(인물 1만 4천여 건)를 읽기 위해 만들었습니다. 그 CD에는": "This tool was originally built to read a clan genealogy CD published in 2009 (about 14,000 people). That CD contains",
"원본 CD 파일은 이 저장소에 없습니다. DBF를 읽는 코드(": "The original CD files are not in this repository. Only the code that reads DBF (",
"원본에서 화면까지": "From source to screen",
"이 들어 있습니다. 공개 저장소와 인터넷 화면에 그대로 올릴 수 없고, 일부만 가려도 남은 조합으로 개인이 특정됩니다.": "That CD holds the real names and lifespans of living people. It cannot go up as it is in a public repository or on the web, and masking part of it still leaves combinations that identify individuals.",
"이 인물 링크 복사": "Copy link to this person",
"이 화면의 인물은 실존하지 않습니다": "The people on this screen do not exist",
"이동 ·": "Move ·",
"이름 · 한자 · 字 · 號 검색": "Name · hanja · 字 · 號",
"이름·한자·자·호 검색": "Search name, hanja, courtesy name, pen name",
"이름에 표준 밖 벽자가 있어 DB가 한글 음으로 적음": "rare hanja outside the KS standard, so the DB writes the sound",
"이어서 분석": "Continue analysis",
"인물": "People",
"인물 3,266건": "3,266 people",
"인물 기록": "Person record",
"인쇄": "Print",
"자(字) 있음": "Courtesy name",
"자기 계보": "their own genealogy",
"자동 추출에서 확인이 필요한 기록 목록": "Records that need review after automatic extraction",
"자동 추출은 참고값입니다. 원문과 대조해야 할 줄을 모아 두었습니다 —": "Automatic extraction is a reference value. Rows that need checking against the source are collected here —",
"전체": "All",
"전체 3,266명 중 21행 표시 · 세대 11개": "showing 21 of 3,266 people · 11 generations",
"접기": "Collapse",
"정근기": "Jeong Geun-gi",
"제품군 · 47": "Suite · 47",
"조건에 맞는 인물이 없습니다. 검색어나 필터를 지워 보세요.": "No person matches. Clear the search or filter.",
"족보 CD의 인물 DB(DBF)를 읽어 부자 관계·출계(出系)·사위 기재까지 살린 계보 트리로 만듭니다. 세대와 파로 좁히고, 이름·한자·자(字)·호(號)로 찾고, 원문 메모와 책 쪽수를 그 자리에서 확인합니다. 모든 계산은 브라우저 안에서 끝나고, 원본은 어디로도 전송되지 않습니다.": "It reads the person DB (DBF) on a jokbo CD and turns it into a lineage tree that keeps father–son links, adoption (出系) and son-in-law entries. Narrow by generation and branch, search by name, hanja, courtesy name (字) or pen name (號), and read the original memo and page number right there. Every calculation finishes in the browser and nothing is sent anywhere.",
"족보 트리 뷰어": "Jokbo Tree Viewer",
"좌윤": "Jwayun",
"좌윤 branch (155 people)": "Jwayun branch (155 people)",
"좌윤공파": "Jwayun branch",
"주요 구역": "Main sections",
"주요 페이지": "Main pages",
"진사": "Jinsa",
"진사 branch (102 people)": "Jinsa branch (102 people)",
"진사공파": "Jinsa branch",
"참봉": "Chambong",
"참봉 branch (2,351 people)": "Chambong branch (2,351 people)",
"참봉공파": "Chambong branch",
"초기화": "Reset",
"출계": "Adoption",
"출계 짝": "Adoption pair",
"출계·입후": "Adoption / heir adoption",
"출계·입후 같은 사람이 생가·양가에 두 번 실린 기록을 한자·세대·生父 표기로 이어 붙입니다. 짝을 찾지 못한 기록은 그대로 남깁니다.": "Adoption and heir-adoption entries: the same person listed in both the birth and the adoptive family is linked by hanja, generation and birth-father notation. Records without a pair are left as they are.",
"통계": "Statistics",
"파": "Branch",
"파별 인원": "People per branch",
"파별 인원 막대 그래프": "Bar chart of people per branch",
"판사": "Pansa",
"판사 branch (170 people)": "Pansa branch (170 people)",
"판사공파": "Pansa branch",
"펼치기": "Expand",
"품질": "Quality",
"한 사람에서 시작한 3,266명의 계보를, 한 화면에서 읽습니다.": "A genealogy of <span class=\"num\" id=\"heroRecords\">3,266</span> people from one ancestor,<br>read on one screen.",
"한 줄기에서 다섯 파로. 4세에서 갈린 파가 세대를 이어가고, 출계한 기록은 생가·양가 두 곳에 남습니다.": "One line splitting into five branches. The branches divided at the fourth generation and carried on through the generations; adopted records remain in both the birth and the adoptive family.",
"한구복": "Han Gu-bok",
"한자 칸": "Hanja cell",
"합성 데이터": "Synthetic data",
"행을 누르면 오른쪽에 인물 기록이 열립니다.": "Press a row and the person record opens on the right.",
"행을 누르면 오른쪽에 인물 기록이 열립니다. / 검색 · ↑↓ 이동 · Esc 초기화": "Press a row and the person record opens on the right. / Search · ↑↓ move · Esc reset",
"현재 목록 CSV": "Current list CSV",
"호(號) 있음": "Pen name",
"확인 구분": "Check type",
"확인 목록": "Review list",
"확인이 필요한 기록": "Records needing review",
"🏛️ NARA 사례 검색(같은 이름) ↗": "🏛️ NARA case search (same name) ↗",
"📜 고문서 판독·빈칸 추정 ↗": "📜 Old-document reading · gap inference ↗",
"🔗 이어서": "🔗 Continue"
};
  var RULES = [["조건에 맞는 인물 ([0-9,]+)명 · 화면 ([0-9]+)행 / 전체 ([0-9,]+)명", "", "$1 people match · $2 rows shown / $3 total"], ["^\\s*판사공파 \\(", "", "Pansa branch ("], ["^\\s*참봉공파 \\(", "", "Chambong branch ("], ["^\\s*진사공파 \\(", "", "Jinsa branch ("], ["^\\s*좌윤공파 \\(", "", "Jwayun branch ("], ["^\\s*생원공파 \\(", "", "Saengwon branch ("], ["^\\s*(\\d+)세 \\((\\d[\\d,]*명)\\)\\s*$", "", "Gen $1 ($2 people)"], ["^\\s*(\\d+)세\\s*$", "", "Gen $1"], ["^\\s*(\\d[\\d,]*)명\\s*$", "", "$1 people"], ["^\\s*(\\d+)세부터 (\\d+)세까지\\s*$", "", "Gen $1 to Gen $2"], ["^\\s*한자 칸 '([^']+)' — 원문 확인 필요\\s*$", "", "Hanja cell '$1' — check the source"], ["^\\s*본인 (\\d+)년생 · 아버지 ([^ ]+) (\\d+)년생 \\(차이 (\\d+)년\\)\\s*$", "", "subject born $1 · father $2 born $3 ($4-year gap)"], ["^\\s*전체 ([\\d,]+)명 중 (\\d+)행 표시 · 세대 (\\d+)개\\s*$", "", "showing $2 of $1 people · $3 generations"], ["^\\s*아버지와 생년 차이가 부자연스러움 \\((\\d+)\\)\\s*$", "", "implausible father–child birth gap ($1)"], ["^\\s*이름에 표준 밖 벽자가 있어 DB가 한글 음으로 적음 \\((\\d+)\\)\\s*$", "", "rare hanja outside KS standard, written by sound in the DB ($1)"], ["^\\s*(\\d+) — (\\d+)세\\s*$", "", "$1 – $2"], ["^\\s*건\\.\\s*$", "", ""], ["\\((\\d[\\d,]*)명\\)", "g", "($1 people)"]];
  var TITLE_EN = "Jokbo Tree Viewer — a genealogy read on one screen";
  var META_EN = {"description": "A tool that opens the DBF records on a Korean genealogy (jokbo) CD as a lineage tree, keeping father–son links, adoption (chulgye) and son-in-law entries. A static web app and Python pipeline with performance, verification and de-identification built in. All people are synthetic.", "og:title": "Jokbo Tree Viewer — 3,266 people on one screen", "og:description": "Search, filter and export a lineage that keeps generation, branch, adoption and son-in-law records. Every person is synthetic data, for privacy.", "og:locale": "en_US"};
  var SITE_CSS = "";

  var KO = /[\uac00-\ud7af]/;
  var KO_G = /[\uac00-\ud7af]/g;
  var script = document.currentScript || document.querySelector('script[src*="i18n.js"]');
  var ds = (script && script.dataset) || {};
  var theme = ds.theme || 'light';
  var slotSel = ds.slot || '';
  var LS_KEY = ds.ls || 'pickle-lang';

  var params;
  try { params = new URLSearchParams(location.search); } catch (e) { params = null; }

  function stored() {
    try {
      var v = localStorage.getItem(LS_KEY);
      return v === 'ko' || v === 'en' ? v : '';
    } catch (e) { return ''; }
  }
  function remember(l) { try { localStorage.setItem(LS_KEY, l); } catch (e) {} }

  function detect() {
    var p = params && String(params.get('lang') || '').toLowerCase();
    if (p === 'ko' || p === 'en') return { lang: p, source: 'url' };
    var s = stored();
    if (s) return { lang: s, source: 'stored' };
    try {
      var tz = (Intl.DateTimeFormat().resolvedOptions().timeZone || '');
      var nl = String(navigator.language || navigator.userLanguage || '').toLowerCase();
      if (tz === 'Asia/Seoul' || /^ko\b/.test(nl) || /^ko-/.test(nl)) return { lang: 'ko', source: 'auto' };
    } catch (e) {}
    return { lang: 'en', source: 'auto' };
  }

  var pick = detect();
  var isEN = pick.lang === 'en';

  function norm(s) { return String(s == null ? '' : s).replace(/\s+/g, ' ').trim(); }

  function lookup(s) {
    var k = norm(s);
    if (!k || !KO.test(k)) return null;
    return Object.prototype.hasOwnProperty.call(DICT, k) ? DICT[k] : null;
  }

  /* Dynamic strings (counts, dates, numbers) — an ordered rule list per site. */
  function eok(n) {
    if (!isFinite(n)) return null;
    var v, u;
    if (n >= 10000) { v = n / 10000; u = 'tn'; }
    else if (n >= 10) { v = n / 10; u = 'bn'; }
    else { v = n * 100; u = 'm'; }
    var d = v >= 100 ? 0 : 1;
    return 'KRW ' + v.toFixed(d).replace(/\.0$/, '') + u;
  }

  function ruleify(s) {
    if (!KO.test(s)) return null;
    /* the DOM may use non-breaking spaces; rules are written with plain ones */
    s = String(s).replace(/[\u00a0\u2007\u202f]/g, ' ').replace(/\s+/g, ' ').trim();
    var out = s;
    for (var i = 0; i < RULES.length; i++) {
      var r = RULES[i], fmt = r[3] || '';
      try {
        if (fmt === 'eok') {
          out = out.replace(new RegExp(r[0], r[1] || 'g'), function (m, g1) {
            var t = eok(parseFloat(String(g1).replace(/,/g, '')));
            return t == null ? m : t;
          });
        } else if (fmt === 'map') {
          /* replacement $n pulls capture n through the dictionary (station names…) */
          out = out.replace(new RegExp(r[0], r[1] || 'g'), function () {
            var caps = Array.prototype.slice.call(arguments, 1, -2);
            return String(r[2]).replace(/\$(\d)/g, function (_, d) {
              var g = caps[Number(d) - 1];
              if (g == null) return '';
              var t = lookup(g);
              return t != null ? t : g;
            });
          });
        } else {
          out = out.replace(new RegExp(r[0], r[1] || 'g'), r[2]);
        }
      } catch (e) { /* noop */ }
    }
    if (out === s) return null;
    var before = (s.match(KO_G) || []).length, after = (out.match(KO_G) || []).length;
    return !after || after <= before * 0.4 ? out : null;
  }

  var ATTRS = ['placeholder', 'aria-label', 'title', 'alt', 'aria-description'];

  function applyAttrs(root) {
    var els = root.querySelectorAll('[placeholder],[aria-label],[title],[alt],[aria-description]');
    for (var i = 0; i < els.length; i++) {
      var el = els[i];
      for (var j = 0; j < ATTRS.length; j++) {
        var a = ATTRS[j], v = el.getAttribute(a);
        if (!v || !KO.test(v)) continue;
        var t = lookup(v) || ruleify(v);
        if (t != null && t !== v) el.setAttribute(a, t);
      }
    }
  }

  /* A text node inside <pre>/<code> can hold several lines; translate line by line so the
     terminal layout and its indentation survive. */
  function applyLines(n) {
    var raw = n.nodeValue;
    if (raw.indexOf('\n') < 0) return null;
    var lines = raw.split('\n'), hit = false;
    for (var i = 0; i < lines.length; i++) {
      var m = lines[i].match(/^(\s*)([\s\S]*?)(\s*)$/);
      if (!m || !KO.test(m[2])) continue;
      var t = lookup(m[2]) || ruleify(m[2]);
      if (t != null) { lines[i] = m[1] + t + m[3]; hit = true; }
    }
    return hit ? lines.join('\n') : null;
  }

  function applyTextNodes(root) {
    var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
    var jobs = [], n, t, r;
    while ((n = walker.nextNode())) {
      if (!n.nodeValue || !KO.test(n.nodeValue)) continue;
      var p = n.parentElement;
      if (p && p.closest('script,style,noscript')) continue;
      t = lookup(n.nodeValue);
      if (t != null) { jobs.push([n, t, 1]); continue; }
      var pl = applyLines(n);
      if (pl != null) { jobs.push([n, pl, 0]); continue; }
      r = ruleify(n.nodeValue);
      if (r != null) jobs.push([n, r, 0]);
    }
    for (var i = 0; i < jobs.length; i++) {
      var node = jobs[i][0], val;
      if (jobs[i][2]) {
        var raw = node.nodeValue;
        var lead = (raw.match(/^\s*/) || [''])[0];
        var trail = (raw.match(/\s*$/) || [''])[0];
        val = lead + jobs[i][1] + trail;
      } else {
        val = jobs[i][1];
      }
      /* writing the same text back would still queue a mutation and spin the observer */
      if (val !== node.nodeValue) node.nodeValue = val;
    }
  }

  /* Block pass: a sentence split by inline markup (<b>, <br>, <em>) is matched whole.
     Interactive or media descendants are never replaced unless the EN edition carries
     its own matching markup, so links, buttons, images and players keep working. */
  var BLOCK_SEL = 'h1,h2,h3,h4,h5,h6,p,li,td,th,summary,figcaption,dt,dd,blockquote,caption,label,div,strong,em,b,small';
  var GUARD = 'a,button,input,select,textarea,img,svg,video,iframe,audio,[role="button"],[onclick]';

  function applyBlocks(root) {
    var els = root.querySelectorAll(BLOCK_SEL);
    for (var i = 0; i < els.length; i++) {
      var el = els[i];
      if (!el.children.length) continue;
      if (!KO.test(el.textContent)) continue;
      var t = lookup(el.innerText) || lookup(el.textContent);
      if (t == null) continue;
      if (el.querySelector(GUARD) && t.indexOf('<a ') === -1 && t.indexOf('<button') === -1) continue;
      /* never throw away ids, tables, lists, lists of charts or media — the page's own
         scripts look these up after load */
      if (el.querySelector('[id],table,ul,ol,svg,canvas,pre,img,video,iframe,audio,input,select,textarea')
          && t.indexOf('id=') < 0) continue;
      /* idempotent: a translation that still holds Korean (a source filename, a hanja cell)
         must not be re-applied on every pass, or the observer would spin forever */
      if (el.getAttribute('data-ls-en') === t) continue;
      el.setAttribute('data-ls-en', t);
      el.innerHTML = t;
    }
  }

  function setMeta() {
    if (!isEN) return;
    if (TITLE_EN && document.title !== TITLE_EN) document.title = TITLE_EN;
    for (var k in META_EN) {
      if (!Object.prototype.hasOwnProperty.call(META_EN, k)) continue;
      var el = document.querySelector('meta[name="' + k + '"],meta[property="' + k + '"]');
      if (el) el.setAttribute('content', META_EN[k]);
    }
  }

  function applyAll() {
    applyBlocks(document.body);
    applyTextNodes(document.body);
    applyAttrs(document.body);
    setMeta();
    document.documentElement.lang = 'en';
    document.documentElement.setAttribute('data-lang', 'en');
  }

  /* ── KO/EN control — header slot, fixed pill as fallback ─────────────────── */
  var CSS = '' +
    '.ls{--ls-line:rgba(127,127,127,.42);--ls-hover:rgba(127,127,127,.14);--ls-on:rgba(127,127,127,.20);' +
    '--ls-ink:#0f172a;color:var(--ls-ink);' +
    'display:inline-flex;align-items:center;gap:0;flex:0 0 auto;padding:2px;border:1px solid var(--ls-line);' +
    'border-radius:999px;font:800 12px/1 ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;' +
    'letter-spacing:.04em;vertical-align:middle}' +
    '.ls[data-ink="light"]{--ls-ink:#f5f7fa;--ls-line:rgba(255,255,255,.30);--ls-hover:rgba(255,255,255,.12);--ls-on:rgba(255,255,255,.18)}' +
    '.ls a{display:inline-flex;align-items:center;justify-content:center;min-width:44px;min-height:44px;padding:0 10px;' +
    'border-radius:999px;color:var(--ls-ink);text-decoration:none;transition:background-color .18s,color .18s}' +
    '.ls a:hover{background:var(--ls-hover)}' +
    '.ls a:focus-visible{outline:2px solid currentColor;outline-offset:2px}' +
    '.ls a[aria-current="true"]{background:var(--ls-on);text-decoration:underline;text-underline-offset:3px;text-decoration-thickness:2px}' +
    '.ls-sep{width:1px;height:14px;background:var(--ls-line)}' +
    '.ls .ls-d{display:contents}' +
    '.ls .ls-m{display:none}' +
    '@media (max-width:640px){.ls .ls-d{display:none}.ls .ls-m{display:inline-flex}}' +
    '#ls-fixed{position:fixed;left:12px;bottom:calc(12px + env(safe-area-inset-bottom));z-index:2147483000;' +
    'background:rgba(18,22,30,.86);color:#f8fafc;--ls-ink:#f8fafc;--ls-line:rgba(255,255,255,.32);' +
    '--ls-hover:rgba(255,255,255,.14);--ls-on:rgba(255,255,255,.22);' +
    '-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);box-shadow:0 6px 22px rgba(0,0,0,.28)}' +
    '#ls-fixed[data-inv="1"]{background:rgba(255,255,255,.92);color:#0f172a;--ls-ink:#0f172a;' +
    '--ls-line:rgba(15,23,42,.18);--ls-hover:rgba(15,23,42,.06);--ls-on:rgba(15,23,42,.12)}' +
    '#ls-fixed{box-sizing:border-box}' +
    '@media print{.ls,#ls-fixed{display:none}}';

  function hrefFor(lang) {
    var u;
    try { u = new URL(location.href); } catch (e) { return lang === 'en' ? '?lang=en' : '?lang=ko'; }
    u.searchParams.set('lang', lang);
    return u.pathname + (u.search || '') + u.hash;
  }

  function esc(s) { return String(s).replace(/"/g, '%22').replace(/</g, '%3C'); }

  function buildSwitch() {
    if (document.getElementById('ls-fixed') || document.querySelector('.ls')) return;
    var st = document.createElement('style');
    st.textContent = CSS + SITE_CSS;
    document.head.appendChild(st);

    var box = document.createElement('div');
    box.className = 'ls';
    box.setAttribute('data-ink', ds.ink || 'dark');
    box.setAttribute('role', 'group');
    box.setAttribute('aria-label', isEN ? 'Language' : 'Language / 언어');
    box.innerHTML =
      '<span class="ls-d">' +
      '<a href="' + esc(hrefFor('ko')) + '" lang="ko" hreflang="ko" data-set-lang="ko"' + (isEN ? '' : ' aria-current="true"') + '>KO</a>' +
      '<span class="ls-sep" aria-hidden="true"></span>' +
      '<a href="' + esc(hrefFor('en')) + '" lang="en" hreflang="en" data-set-lang="en"' + (isEN ? ' aria-current="true"' : '') + '>EN</a>' +
      '</span>' +
      '<a class="ls-m" href="' + esc(hrefFor(isEN ? 'ko' : 'en')) + '" lang="' + (isEN ? 'ko' : 'en') + '"' +
      ' hreflang="' + (isEN ? 'ko' : 'en') + '" data-set-lang="' + (isEN ? 'ko' : 'en') + '"' +
      ' aria-label="' + (isEN ? 'View in Korean' : 'View in English') + '">' + (isEN ? 'KO' : 'EN') + '</a>';

    var host = null;
    if (slotSel) {
      try { host = document.querySelector(slotSel); } catch (e) { host = null; }
    }
    if (host) host.appendChild(box);
    else { box.id = 'ls-fixed'; document.body.appendChild(box); }

    box.addEventListener('click', function (ev) {
      var a = ev.target.closest ? ev.target.closest('[data-set-lang]') : null;
      if (a) remember(a.getAttribute('data-set-lang'));
    });
  }

  function start() {
    if (isEN) applyAll();
    buildSwitch();
    if (!isEN) return;
    /* run as soon as the page rewrites itself (live dashboards redraw every tick), but
       never re-enter from our own edits */
    /* Re-apply from a macrotask, never from a microtask: a page that redraws itself must be
       allowed to paint, and a cheap periodic sweep covers live dashboards that rewrite text
       between mutations. */
    var timer = null;
    function pass() {
      timer = null;
      try { applyAll(); } catch (e) { /* noop */ }
    }
    function schedule() { if (!timer) timer = setTimeout(pass, 0); }
    var obs = new MutationObserver(schedule);
    obs.observe(document.body, { childList: true, subtree: true, characterData: true });
    var sweeps = 0;
    var sweep = setInterval(function () {
      pass();
      if (++sweeps > 24) clearInterval(sweep);   /* ~10 s of cover for live redraws */
    }, 400);
  }

  function boot() {
    var delay = Number(ds.delay || 0);
    if (ds.when === 'load') setTimeout(start, delay || 150);
    else start();
  }
  if (document.readyState === 'complete') boot();
  else if (ds.when === 'load') window.addEventListener('load', boot);
  else if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();

  window.__lsPick = pick;
})();
