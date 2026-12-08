/* 족보 트리 뷰어 — 화면 로직
   외부 라이브러리 0. 계보 문서(data/jokbo.json)를 읽어 트리·상세·통계·내보내기를 그린다. */
(function () {
  'use strict';

  var DATA = null;          // { meta, stats, checks, persons }
  var BY_ID = {};           // id -> person
  var CHILDREN_COUNT = {};
  var EXPANDED = new Set();
  var SELECTED = null;
  var VISIBLE = [];         // 현재 화면에 그려진 순서 (키보드 이동용)
  var STATE = { q: '', gen: '', branch: '', type: 'all' };

  var $ = function (sel, root) { return (root || document).querySelector(sel); };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };

  var TYPE_LABEL = { son: '아들', daughter: '딸', inlaw: '딸(壻)', out: '출계' };

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function num(n) { return Number(n || 0).toLocaleString('ko-KR'); }
  function readYear(p, key) { return p[key] ? p[key] + '년' : '—'; }

  /* ── 불러오기 ─────────────────────────────────────────────────────────── */
  function boot() {
    fetch('data/jokbo.json', { cache: 'no-cache' })
      .then(function (r) {
        if (!r.ok) throw new Error('HTTP ' + r.status);
        return r.json();
      })
      .then(init)
      .catch(function (err) {
        var meta = $('#listMeta');
        if (meta) meta.textContent = '데이터를 불러오지 못했습니다 (' + err.message + ') — 웹 서버로 열어 주세요.';
      });
  }

  function init(data) {
    DATA = data;
    data.persons.forEach(function (p) {
      BY_ID[p.id] = p;
      CHILDREN_COUNT[p.id] = p.children.length;
    });
    // 처음에는 1~3세대를 펼쳐 둔다 (세대 구조가 한눈에 보이도록)
    data.persons.forEach(function (p) {
      if (p.gen <= 3) EXPANDED.add(p.id);
    });

    fillHero();
    fillFilters();
    renderTree();
    renderCharts();
    renderChecks();
    bindEvents();
    openFromHash();
  }

  function fillHero() {
    var s = DATA.stats, m = DATA.meta;
    $('#heroRecords').textContent = num(s.records);
    $('#factRecords').textContent = num(s.records);
    $('#factGens').textContent = num(s.generations);
    $('#factBranches').textContent = num(s.byBranch.filter(function (b) { return b.branch !== '(미기재)'; }).length);
    $('#factPairs').textContent = num(s.pairs);
    document.title = m.title + ' — 족보 트리 뷰어 · ' + num(s.records) + '명';
    $('#kvBirth').textContent = s.birthRange ? s.birthRange[0] + ' – ' + s.birthRange[1] : '—';
    $('#kvDeath').textContent = s.deathRange ? s.deathRange[0] + ' – ' + s.deathRange[1] : '—';
    $('#kvJa').textContent = num(s.withJa) + '명';
    $('#kvHo').textContent = num(s.withHo) + '명';
    $('#kvSp').textContent = num(s.withSpouse) + '명';
    $('#kvRare').textContent = num(s.rare) + '명';
    $('#checkCount').textContent = num(DATA.checks.length);
    $('#genHint').textContent = '1세부터 ' + s.generations + '세까지';
  }

  function fillFilters() {
    var gen = $('#fGen'), br = $('#fBranch');
    DATA.stats.byGeneration.forEach(function (g) {
      var o = document.createElement('option');
      o.value = String(g.gen);
      o.textContent = g.gen + '세 (' + num(g.count) + '명)';
      gen.appendChild(o);
    });
    DATA.stats.byBranch.forEach(function (b) {
      if (b.branch === '(미기재)') return;
      var o = document.createElement('option');
      o.value = b.branch;
      o.textContent = b.branch + ' (' + num(b.count) + '명)';
      br.appendChild(o);
    });
    var kinds = {};
    DATA.checks.forEach(function (c) { kinds[c.kind] = (kinds[c.kind] || 0) + 1; });
    var fc = $('#fCheck');
    Object.keys(kinds).forEach(function (k) {
      var o = document.createElement('option');
      o.value = k;
      o.textContent = k + ' (' + kinds[k] + ')';
      fc.appendChild(o);
    });
  }

  /* ── 트리 ─────────────────────────────────────────────────────────────── */
  function matches(p) {
    if (STATE.gen && p.gen !== Number(STATE.gen)) return false;
    if (STATE.branch && p.branch !== STATE.branch) return false;
    if (STATE.type !== 'all' && p.type !== STATE.type) return false;
    if (STATE.q) {
      var q = STATE.q.toLowerCase();
      var hay = [p.name, p.hanja, p.ja || '', p.ho || '', p.branch || ''].join(' ').toLowerCase();
      if (hay.indexOf(q) === -1) return false;
    }
    return true;
  }

  function hasMatchInSubtree(id, memo) {
    if (memo[id] !== undefined) return memo[id];
    var p = BY_ID[id];
    var own = matches(p);
    if (own) { memo[id] = true; return true; }
    var any = p.children.some(function (c) { return hasMatchInSubtree(c, memo); });
    memo[id] = any;
    return any;
  }

  function highlight(text) {
    var t = esc(text);
    if (!STATE.q) return t;
    var q = STATE.q.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    try {
      return t.replace(new RegExp('(' + q + ')', 'gi'), '<mark>$1</mark>');
    } catch (e) { return t; }
  }

  function renderTree() {
    var tree = $('#tree');
    var memo = {};
    var filtering = Boolean(STATE.q || STATE.gen || STATE.branch || STATE.type !== 'all');
    var frag = document.createDocumentFragment();
    VISIBLE = [];
    var matched = 0;

    function walk(id, depth) {
      var p = BY_ID[id];
      var show = !filtering || hasMatchInSubtree(id, memo);
      if (!show) return;
      if (matches(p)) matched += 1;

      var hasKids = p.children.length > 0;
      var open = EXPANDED.has(id) || (filtering && hasKids);
      var li = document.createElement('li');
      li.className = 'row';
      li.setAttribute('role', 'treeitem');
      li.setAttribute('aria-level', String(depth));
      li.setAttribute('tabindex', '-1');
      li.dataset.id = String(id);
      li.style.paddingLeft = Math.min(depth - 1, 10) * 16 + 'px';
      li.setAttribute('aria-selected', SELECTED === id ? 'true' : 'false');
      if (hasKids) li.setAttribute('aria-expanded', open ? 'true' : 'false');

      var tags = '';
      if (p.type === 'inlaw') tags += '<span class="tag f">壻</span>';
      if (p.type === 'out') tags += '<span class="tag o">出系</span>';
      if (p.rare) tags += '<span class="tag r">僻字</span>';

      li.innerHTML =
        '<button type="button" class="tw' + (hasKids ? '' : ' leaf') + '" ' +
        'aria-label="' + (open ? '접기' : '펼치기') + '" tabindex="-1" data-toggle="' + id + '">' +
        '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="' + (open ? 'M6 9l6 6 6-6' : 'M9 6l6 6-6 6') + '"/></svg></button>' +
        '<span class="gen">' + p.gen + '세</span>' +
        '<span class="nm">' + highlight(p.name) + '</span>' +
        '<span class="hj">' + highlight(p.hanja) + '</span>' +
        '<span class="tags">' + tags + '</span>';

      frag.appendChild(li);
      VISIBLE.push({ id: id, el: li, hasKids: hasKids });

      if (hasKids && open) {
        p.children.forEach(function (c) { walk(c, depth + 1); });
      }
    }

    DATA.persons.forEach(function (p) {
      if (p.father === null) walk(p.id, 1);
    });

    tree.innerHTML = '';
    tree.appendChild(frag);
    $('#treeEmpty').hidden = matched > 0;
    $('#listMeta').textContent = filtering
      ? '조건에 맞는 인물 ' + num(matched) + '명 · 화면 ' + num(VISIBLE.length) + '행 / 전체 ' + num(DATA.stats.records) + '명'
      : '전체 ' + num(DATA.stats.records) + '명 중 ' + num(VISIBLE.length) + '행 표시 · 세대 ' + DATA.stats.generations + '개';

    if (SELECTED !== null) {
      var sel = tree.querySelector('.row[data-id="' + SELECTED + '"]');
      if (sel) sel.setAttribute('aria-selected', 'true');
    }
  }

  function toggle(id) {
    if (EXPANDED.has(id)) EXPANDED.delete(id); else EXPANDED.add(id);
    renderTree();
    focusRow(id);
  }

  function focusRow(id) {
    var el = $('#tree .row[data-id="' + id + '"]');
    if (el) el.focus({ preventScroll: false });
  }

  /* ── 상세 ─────────────────────────────────────────────────────────────── */
  function ancestors(p) {
    var out = [];
    var cur = p;
    var guard = 0;
    while (cur && cur.father !== null && guard++ < 40) {
      cur = BY_ID[cur.father];
      out.unshift(cur);
    }
    return out;
  }

  function select(id, opts) {
    var p = BY_ID[id];
    if (!p) return;
    SELECTED = id;
    $$('#tree .row').forEach(function (el) {
      el.setAttribute('aria-selected', el.dataset.id === String(id) ? 'true' : 'false');
    });
    renderDetail(p);
    if (location.hash !== '#p=' + id) {
      history.replaceState(null, '', '#p=' + id);
    }
    if (opts && opts.scroll) {
      var pane = $('#detailPane');
      if (pane && window.matchMedia('(max-width: 900px)').matches) {
        pane.scrollIntoView({ block: 'start' });
      }
    }
  }

  function renderDetail(p) {
    var crumb = ancestors(p).map(function (a) {
      return '<a href="#p=' + a.id + '" data-goto="' + a.id + '">' + esc(a.hanja) + ' ' + esc(a.name) + '</a>';
    }).join('<span class="sep">›</span>');
    var father = p.father !== null ? BY_ID[p.father] : null;

    var rows = [
      ['생년 · 몰년', readYear(p, 'by') + ' · ' + readYear(p, 'dy')],
      ['자(字) · 호(號)', (p.ja || '—') + ' · ' + (p.ho || '—')],
      ['배우자', p.sp && p.sp.length ? p.sp.join(' / ') : '—'],
      ['아버지', father ? esc(father.hanja) + ' ' + esc(father.name) : '— (시조)'],
      ['파', esc(p.branch || '—')],
      ['기록 위치', (p.vol ? p.vol + '권 ' : '') + (p.page ? p.page + '쪽' : '—') +
        (p.pdfPage ? ' (PDF ' + p.pdfPage + '쪽' + (p.row ? ' ' + p.row + '단' : '') + ')' : '')]
    ];

    var kids = p.children.map(function (c) {
      var q = BY_ID[c];
      return '<li><button type="button" data-goto="' + c + '">' + esc(q.hanja) + ' ' + esc(q.name) +
        (q.type !== 'son' ? ' <span class="tag ' + (q.type === 'out' ? 'o' : 'f') + '">' + TYPE_LABEL[q.type] + '</span>' : '') +
        '</button></li>';
    }).join('');

    var pair = '';
    if (p.pair !== undefined && p.pair !== null) {
      var q2 = BY_ID[p.pair];
      pair = '<p class="block-h">출계 · 입후 짝</p><ul class="family"><li><button type="button" data-goto="' + q2.id + '">' +
        esc(q2.hanja) + ' ' + esc(q2.name) + ' · ' + q2.gen + '세 ' + esc(q2.branch || '') + ' · ' + TYPE_LABEL[q2.type] +
        '</button></li></ul>';
    }

    var warn = '';
    var mine = DATA.checks.filter(function (c) { return c.id === p.id; });
    if (mine.length) {
      warn = '<div class="warn-box"><b>확인 필요</b><br>' + mine.map(function (c) {
        return esc(c.kind) + ' — ' + esc(c.msg || '');
      }).join('<br>') + '</div>';
    }

    $('#detail').innerHTML =
      '<div class="d-name"><span class="ko">' + esc(p.name) + '</span>' +
      '<span class="hj">' + esc(p.hanja) + '</span>' +
      (p.rare ? '<span class="tag r">僻字</span>' : '') + '</div>' +
      '<p class="d-sub">' + p.gen + '세 · ' + esc(p.branch || '미기재') + ' · ' + TYPE_LABEL[p.type] +
      ' · 기록 #' + p.id + '</p>' +
      (crumb ? '<p class="crumb">' + crumb + '<span class="sep">›</span><b>' + esc(p.name) + '</b></p>' : '') +
      '<dl class="dl-grid">' + rows.map(function (r) {
        return '<div><dt>' + r[0] + '</dt><dd' + (/[0-9]/.test(r[1]) ? ' class="mono"' : '') + '>' + r[1] + '</dd></div>';
      }).join('') + '</dl>' +
      (p.memo ? '<p class="block-h">원문(한자) 메모</p><div class="memo">' + esc(p.memo) + '</div>' : '') +
      (p.memoKo ? '<p class="block-h">한글 독음 메모</p><div class="memo memo-ko">' + esc(p.memoKo) + '</div>' : '') +
      (p.note ? '<p class="block-h">주기(註記)</p><p>' + esc(p.note) + '</p>' : '') +
      (kids ? '<p class="block-h">자녀 · ' + p.children.length + '명</p><ul class="family">' + kids + '</ul>' : '') +
      pair + warn;

    $('#detail').scrollTop = 0;
  }

  /* ── 통계 ─────────────────────────────────────────────────────────────── */
  function bar(label, count, max, pressed, kind) {
    var pct = max ? Math.max(2, Math.round((count / max) * 100)) : 0;
    return '<button type="button" class="bar" data-kind="' + kind + '" data-value="' + esc(label) + '" aria-pressed="' + (pressed ? 'true' : 'false') + '">' +
      '<span class="lbl">' + esc(label) + '</span>' +
      '<span class="track"><span class="bar-fill" style="width:' + pct + '%"></span></span>' +
      '<span class="val">' + num(count) + '</span></button>';
  }

  function renderCharts() {
    var s = DATA.stats;
    var maxGen = Math.max.apply(null, s.byGeneration.map(function (g) { return g.count; }));
    $('#genChart').innerHTML = s.byGeneration.map(function (g) {
      return bar(g.gen + '세', g.count, maxGen, STATE.gen === String(g.gen), 'gen');
    }).join('');

    var branchRows = s.byBranch.slice();
    var maxBr = Math.max.apply(null, branchRows.map(function (b) { return b.count; }));
    $('#branchChart').innerHTML = branchRows.map(function (b) {
      var label = b.branch === '(미기재)' ? '미기재' : b.branch.replace('공파', '');
      return bar(label, b.count, maxBr, STATE.branch === b.branch, 'branch');
    }).join('');
  }

  /* ── 확인 목록 ────────────────────────────────────────────────────────── */
  function renderChecks() {
    var kind = $('#fCheck').value;
    var rows = DATA.checks.filter(function (c) { return !kind || c.kind === kind; });
    var body = $('#checkTable tbody');
    body.innerHTML = rows.slice(0, 400).map(function (c) {
      var p = BY_ID[c.id];
      return '<tr><td class="kind">' + esc(c.kind) + '</td>' +
        '<td class="who"><button type="button" data-goto="' + c.id + '">' + esc(p ? p.name : '#' + c.id) + '</button></td>' +
        '<td class="msg">' + esc(c.msg || '') + '</td></tr>';
    }).join('');
    if (rows.length > 400) {
      body.innerHTML += '<tr><td colspan="3" class="msg">외 ' + num(rows.length - 400) + '건 — 구분을 좁혀 보세요.</td></tr>';
    }
  }

  /* ── 내보내기 ─────────────────────────────────────────────────────────── */
  function currentRows() {
    var out = [];
    (function walk(id) {
      var p = BY_ID[id];
      var filtering = Boolean(STATE.q || STATE.gen || STATE.branch || STATE.type !== 'all');
      var memo = {};
      if (filtering && !hasMatchInSubtree(id, memo)) return;
      if (matches(p)) out.push(p);
      p.children.forEach(walk);
    })(0);
    return out;
  }

  function download(name, text, type) {
    var blob = new Blob([text], { type: type || 'text/plain;charset=utf-8' });
    var url = URL.createObjectURL(blob);
    var a = document.createElement('a');
    a.href = url;
    a.download = name;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 2000);
    var note = $('#exportNote');
    note.textContent = name + ' 내려받기 시작 (' + num(currentRows().length) + '명)';
  }

  function toCsv(rows) {
    var head = ['id', '세', '이름', '한자', '성별', '구분', '아버지', '출생순', '파', '생년', '몰년', '자', '호', '배우자', '책권', '쪽', '주기'];
    var lines = [head.join(',')];
    rows.forEach(function (p) {
      var f = p.father !== null ? BY_ID[p.father] : null;
      var cells = [p.id, p.gen, p.name, p.hanja, p.sex === 'F' ? '여' : '남', TYPE_LABEL[p.type],
        f ? f.name : '', p.order, p.branch, p.by || '', p.dy || '', p.ja || '', p.ho || '',
        (p.sp || []).join(' / '), p.vol, p.page, p.note || ''];
      lines.push(cells.map(function (c) {
        var s = String(c == null ? '' : c);
        return /[",\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
      }).join(','));
    });
    return '\ufeff' + lines.join('\r\n');
  }

  function toOutline(rows) {
    var set = {};
    rows.forEach(function (p) { set[p.id] = true; });
    return rows.map(function (p) {
      var marks = { son: '子', daughter: '女', inlaw: '女(壻)', out: '子(出系)' };
      return new Array(Math.max(0, p.gen - 1) + 1).join('  ') + p.gen + '세 ' + marks[p.type] + ' ' +
        p.hanja + '(' + p.name + ')' + (p.by ? ' ' + p.by + '~' + (p.dy || '') : '') +
        (p.adopted ? ' ←生父 ' + p.birthFather : '') + '  [' + p.vol + '권 ' + p.page + '쪽]';
    }).join('\n') + '\n';
  }

  function toJson(rows) {
    var ids = {};
    rows.forEach(function (p) { ids[p.id] = true; });
    return JSON.stringify({
      meta: DATA.meta,
      exportedAt: new Date().toISOString(),
      filter: { q: STATE.q, gen: STATE.gen, branch: STATE.branch, type: STATE.type },
      count: rows.length,
      persons: rows
    }, null, 2);
  }

  /* ── 이벤트 ───────────────────────────────────────────────────────────── */
  function applyAndRender() {
    renderTree();
    renderCharts();
  }

  function bindEvents() {
    $('#q').addEventListener('input', function (e) {
      STATE.q = e.target.value.trim();
      $('#btnClear').hidden = !STATE.q;
      applyAndRender();
    });
    $('#btnClear').addEventListener('click', function () {
      STATE.q = '';
      $('#q').value = '';
      $('#btnClear').hidden = true;
      applyAndRender();
      $('#q').focus();
    });
    $('#fGen').addEventListener('change', function (e) {
      STATE.gen = e.target.value;
      applyAndRender();
    });
    $('#fBranch').addEventListener('change', function (e) {
      STATE.branch = e.target.value;
      applyAndRender();
    });
    $('#chips').addEventListener('click', function (e) {
      var btn = e.target.closest('.chip');
      if (!btn) return;
      STATE.type = btn.dataset.type;
      $$('#chips .chip').forEach(function (c) {
        c.setAttribute('aria-pressed', c === btn ? 'true' : 'false');
      });
      applyAndRender();
    });
    $('#btnExpand').addEventListener('click', function () {
      DATA.persons.forEach(function (p) { if (p.children.length) EXPANDED.add(p.id); });
      renderTree();
    });
    $('#btnCollapse').addEventListener('click', function () {
      EXPANDED.clear();
      renderTree();
    });

    $('#tree').addEventListener('click', function (e) {
      var tw = e.target.closest('[data-toggle]');
      if (tw) { e.stopPropagation(); toggle(Number(tw.dataset.toggle)); return; }
      var row = e.target.closest('.row');
      if (row) select(Number(row.dataset.id), { scroll: true });
    });

    $('#tree').addEventListener('keydown', function (e) {
      var idx = VISIBLE.findIndex(function (v) { return v.el === document.activeElement; });
      if (idx < 0 && e.key !== '/') return;
      var cur = VISIBLE[idx];
      if (e.key === 'ArrowDown') {
        e.preventDefault();
        var next = VISIBLE[Math.min(VISIBLE.length - 1, idx + 1)];
        if (next) { next.el.setAttribute('tabindex', '0'); next.el.focus(); }
      } else if (e.key === 'ArrowUp') {
        e.preventDefault();
        var prev = VISIBLE[Math.max(0, idx - 1)];
        if (prev) { prev.el.setAttribute('tabindex', '0'); prev.el.focus(); }
      } else if (e.key === 'ArrowRight' && cur && cur.hasKids) {
        e.preventDefault();
        if (!EXPANDED.has(cur.id)) { EXPANDED.add(cur.id); renderTree(); focusRow(cur.id); }
      } else if (e.key === 'ArrowLeft' && cur && cur.hasKids) {
        e.preventDefault();
        if (EXPANDED.has(cur.id)) { EXPANDED.delete(cur.id); renderTree(); focusRow(cur.id); }
      } else if (e.key === 'Enter' && cur) {
        e.preventDefault();
        select(cur.id, { scroll: true });
      } else if (e.key === 'Home') {
        e.preventDefault();
        if (VISIBLE[0]) VISIBLE[0].el.focus();
      } else if (e.key === 'End') {
        e.preventDefault();
        if (VISIBLE.length) VISIBLE[VISIBLE.length - 1].el.focus();
      }
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === '/' && !/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName)) {
        e.preventDefault();
        $('#q').focus();
      } else if (e.key === 'Escape' && document.activeElement === $('#q')) {
        STATE.q = '';
        $('#q').value = '';
        $('#btnClear').hidden = true;
        applyAndRender();
        $('#q').blur();
      }
    });

    document.addEventListener('click', function (e) {
      var go = e.target.closest('[data-goto]');
      if (go) {
        e.preventDefault();
        var id = Number(go.dataset.goto);
        ensureVisible(id);
        select(id, { scroll: true });
      }
      var barEl = e.target.closest('.bar');
      if (barEl) {
        var kind = barEl.dataset.kind, value = barEl.dataset.value;
        if (kind === 'gen') {
          var g = value.replace('세', '');
          STATE.gen = STATE.gen === g ? '' : g;
          $('#fGen').value = STATE.gen;
        } else {
          var opt = $$('#fBranch option').filter(function (o) { return o.textContent.indexOf(value) === 0; })[0];
          var full = opt ? opt.value : value;
          STATE.branch = STATE.branch === full ? '' : full;
          $('#fBranch').value = STATE.branch;
        }
        applyAndRender();
      }
    });

    $('#btnCsv').addEventListener('click', function () { download('jokbo_view.csv', toCsv(currentRows()), 'text/csv;charset=utf-8'); });
    $('#btnJson').addEventListener('click', function () { download('jokbo_view.json', toJson(currentRows()), 'application/json;charset=utf-8'); });
    $('#btnOutline').addEventListener('click', function () { download('jokbo_outline.txt', toOutline(currentRows()), 'text/plain;charset=utf-8'); });
    $('#btnPrint').addEventListener('click', function () { window.print(); });
    $('#btnLink').addEventListener('click', function () {
      if (SELECTED === null) return;
      var url = location.href.split('#')[0] + '#p=' + SELECTED;
      var done = function () { $('#exportNote').textContent = '이 인물 주소를 복사했습니다.'; };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(url).then(done, function () { $('#exportNote').textContent = url; });
      } else {
        $('#exportNote').textContent = url;
      }
    });
    $('#fCheck').addEventListener('change', renderChecks);
    window.addEventListener('hashchange', openFromHash);
  }

  function ensureVisible(id) {
    var chain = [];
    var cur = BY_ID[id];
    while (cur && cur.father !== null) {
      cur = BY_ID[cur.father];
      chain.unshift(cur.id);
    }
    chain.forEach(function (a) { EXPANDED.add(a); });
    renderTree();
  }

  function openFromHash() {
    var m = /^#p=(\d+)$/.exec(location.hash);
    if (!m) return;
    var id = Number(m[1]);
    if (!BY_ID[id]) return;
    ensureVisible(id);
    select(id);
    var row = $('#tree .row[data-id="' + id + '"]');
    if (row) row.scrollIntoView({ block: 'center' });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();
