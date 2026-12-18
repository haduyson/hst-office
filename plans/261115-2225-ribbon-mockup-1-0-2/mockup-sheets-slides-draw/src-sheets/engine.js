/* ---------- Geometry (px), identical to the approved HST Writer mock-up ---------- */
const TITLE_H = 30, TAB_H = 35, BODY_H = 112, PANEL_H = 106, QUICK_H = 45, GAP_RIGHT = 8;
function bannerFull(W){ const w = W <= 1440 ? 260 : Math.min(360, 260 + (W - 1440) * 100 / 480); return {w: Math.round(w), h: Math.round(w * 104 / 360)}; }
const BANNER_COLLAPSED = {w: 260, h: 75};
/* room kept for the ˄ / ˅ button at the bottom right of the command area, so the last group's caption never runs under it */
const COLLAPSE_W = 20;

/* ---------- Rendering helpers ---------- */
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
let CMD = {}, TABS = {}, APP = null;
/* Command table of one app: shared commands, the app's own ones, then shortcut and description from the product data. */
const CMD_CACHE = {};
function buildCmd(app){ if (CMD_CACHE[app]) return CMD_CACHE[app]; const a = APPS[app]; const out = {}; const keys = SHORTCUTS[a.key] || {};
  for (const [id, c0] of Object.entries(Object.assign({}, CMD_BASE, a.cmd))) { const c = Object.assign({}, c0);
    const bare = c.u.replace(/^\.uno:/, '').replace(/\?.*$/, '');
    c.i = iconOf(c); if (c.k === undefined) c.k = keys[bare] || keys[c.u] || '';
    if (!c.d) c.d = DESC[c.u] || DESC['.uno:' + bare] || DESC[bare] || '';
    out[id] = c; }
  return (CMD_CACHE[app] = out); }
function icon(id, big){ const c = CMD[id]; const name = c ? c.i : id; const set = big ? ICONS.L : ICONS.S; const src = set[name] || (big ? ICONS.S[name] : ICONS.L[name]); const s = big ? 24 : 16;
  const img = src ? `<img src="${src}" width="${s}" height="${s}" alt="">` : `<span style="width:${s}px;height:${s}px;display:inline-block"></span>`;
  return big ? `<span class="slot32">${img}</span>` : img; }
/* Large-button label: at most 2 lines, split at the space that best balances the two lines; ▾ ends line 2. */
function twoLines(n){ const w = n.split(' '); if (w.length < 2 || n.length <= 7) return [n, ''];
  let best = null; for (let i = 1; i < w.length; i++) { const a = w.slice(0, i).join(' '), b = w.slice(i).join(' '); const m = Math.max(a.length, b.length); if (!best || m < best[2]) best = [a, b, m]; }
  return [best[0], best[1]]; }
function bigBtn(id){ const c = CMD[id]; const [l1, l2] = twoLines(c.n);
  const car = c.m ? '<span class="car"></span>' : '';
  const lbl = l2 ? `${esc(l1)}<br>${esc(l2)}${car}` : (c.m ? `${esc(l1)}<br>${car}` : esc(l1));
  return `<button class="hw-lb${c.m ? ' split' : ''}" data-cmd="${id}" aria-label="${esc(c.n)}"><span class="top">${icon(id, true)}</span><span class="bot"><span class="lbl">${lbl}</span></span></button>`; }
function smallBtn(id, label){ const c = CMD[id];
  return `<button class="hw-sb${label ? '' : ' icon'}${c.on ? ' on' : ''}" data-cmd="${id}" aria-label="${esc(c.n)}"><span class="m">${icon(id, false)}${label ? `<span>${esc(c.n)}</span>` : ''}</span>${c.m ? '<span class="dd"><span class="car"></span></span>' : ''}</button>`; }
function grid(ids, label){ const n = ids.length, cols = Math.ceil(n / 3), per = Math.ceil(n / cols); let h = '';
  for (let c = 0; c < cols; c++) h += `<div class="hw-col">${ids.slice(c * per, c * per + per).map(id => smallBtn(id, label)).join('')}</div>`; return h; }
const COMBO = {font: ['fontname', 128, () => APP === 'sheets' ? 'Carlito' : 'Carlito'], size: ['fontsize', 46, () => APP === 'sheets' ? '11' : '18'], numfmt: ['numfmt', 128, () => 'Chung']};
function rowItems(items){ return items.map(x => x === '|' ? '<span class="gap"></span>'
  : COMBO[x] ? `<div class="hw-combo" data-cmd="${COMBO[x][0]}" style="width:${COMBO[x][1]}px"><span>${COMBO[x][2]()}</span><b><span class="chev-dn"></span></b></div>`
  : x[0] === '+' ? smallBtn(x.slice(1), true) : smallBtn(x, false)).join(''); }
/* Gallery tiles: 96 px wide, ▴ ▾ More scroller of 16 px (same as the Writer Styles gallery). */
function tile(g, t, i){ const sel = i === 0 ? ' sel' : '';
  if (g.type === 'cell') return `<button class="hw-tile cell${sel}" aria-label="${esc(t[0])}"><span style="${t[1]}">${esc(t[0])}</span></button>`;
  if (g.type === 'theme') return `<button class="hw-tile theme${sel}" aria-label="Chủ đề ${esc(t[0])}"><span class="sw">${t[1].map(c => `<i style="background:${c}"></i>`).join('')}</span><span class="tl">${esc(t[0])}</span></button>`;
  const src = ICONS.L[t[1]] || ICONS.S[t[1]];
  return `<button class="hw-tile pic${sel}" aria-label="${esc(t[2] || t[0])}" title="${esc(t[2] || t[0])}">${src ? `<img src="${src}" width="${t[1].startsWith('lay-') ? 40 : 32}" height="${t[1].startsWith('lay-') ? 30 : 32}" alt="">` : ''}<span class="tl">${esc(t[0])}</span></button>`; }
function gallery(kind, n){ const g = GALLERIES[kind];
  return `<div class="hw-gal" data-cmd="${g.cmd}">${g.tiles.slice(0, n).map((t, i) => tile(g, t, i)).join('')}<div class="hw-gal-sc"><button aria-label="Hàng trước"><span class="chev-up"></span></button><button aria-label="Hàng sau"><span class="chev-dn"></span></button><button aria-label="Xem hết"><span class="car"></span></button></div></div>`; }
function colHTML(spec){ switch (spec[0]) {
  case 'big': return bigBtn(spec[1]);
  case 'grid': return grid(spec[1], spec[2]);
  case 'rows2': return `<div class="hw-rows2">${spec[1].map(r => `<div class="hw-row">${rowItems(r)}</div>`).join('')}</div>`;
  case 'rows3': return `<div class="hw-rows3">${spec[1].map(r => `<div class="hw-row">${rowItems(r)}</div>`).join('')}</div>`;
  case 'gal': return gallery(spec[1], spec[2]); } return ''; }
function groupHTML(g, st){
  if (st === 'C') return `<div class="hw-grp st-C" data-g="${g.id}" data-state="C"><span class="badge b-C">C</span><button class="hw-fold" data-fold="${g.id}" data-cmd="${CMD[g.icon] ? g.icon : ''}" aria-haspopup="true" aria-label="${esc(g.name)}">${icon(g.icon, true)}<span class="lbl">${esc(g.name)}<span class="car"></span></span></button></div>`;
  return `<div class="hw-grp${g.launch ? ' has-launch' : ''}" data-g="${g.id}" data-state="${st}"><span class="badge b-${st}">${st}</span><div class="hw-grp-body">${g[st].map(colHTML).join('')}</div><div class="hw-cap">${esc(g.name)}${g.launch ? `<button class="hw-launch" aria-label="Mở hộp thoại ${esc(g.name)}" data-launch="${g.id}"><i></i></button>` : ''}</div></div>`; }

/* ---------- Document area of each app (static picture of the work area; the command area is what this page is about) ---------- */
function docHTML(app){
  if (app === 'sheets') { const cols = 'ABCDEFGHIJKLMNOPQRSTU'.split('');
    const data = [['', 'BẢNG LƯƠNG THÁNG 11/2026', '', '', ''], ['STT', 'Họ và tên', 'Chức vụ', 'Ngày công', 'Thực lĩnh (đ)'], ['1', 'Nguyễn Văn An', 'Trưởng phòng', '22', '18.500.000'], ['2', 'Trần Thị Bích', 'Kế toán', '22', '12.300.000'], ['3', 'Lê Hoàng Dũng', 'Chuyên viên', '21', '10.750.000'], ['4', 'Phạm Thu Hương', 'Văn thư', '22', '8.900.000'], ['', 'Tổng cộng', '', '', '50.450.000']];
    const w = [46, 170, 120, 84, 120]; let rows = '';
    for (let r = 0; r < 11; r++) { rows += `<tr><th>${r + 1}</th>${cols.map((c, ci) => { const v = (data[r] || [])[ci] || ''; const cls = r === 1 && ci < 5 ? ' class="h"' : r === 0 && ci === 1 ? ' class="t"' : (ci === 4 || ci === 3) && r > 1 ? ' class="n"' : '';
      return `<td${cls}${ci < 5 ? ` style="width:${w[ci]}px;max-width:${w[ci]}px"` : ''}>${esc(v)}</td>`; }).join('')}</tr>`; }
    return `<div class="sx-fbar"><span class="nb">A1</span><span class="fx">fx</span><span class="fv"></span></div><div class="sx-grid"><table><tr><th class="corner"></th>${cols.map((c, i) => `<th${i === 0 ? ' class="on"' : ''}>${c}</th>`).join('')}</tr>${rows}</table></div><div class="sx-sheets"><span class="on">Trang tính1</span><span>+</span></div>`; }
  if (app === 'slides') return `<div class="sl-pane"><div class="sl-thumb on"><b>1</b><i></i></div><div class="sl-thumb"><b>2</b><i></i></div><div class="sl-thumb"><b>3</b><i></i></div></div><div class="sl-stage"><div class="sl-slide"><div class="sl-t">Kế hoạch chuyển đổi số năm 2026</div><div class="sl-b"><p>• Dùng HST Office cho toàn bộ cán bộ, công chức</p><p>• Văn bản đúng thể thức Nghị định 30/2020/NĐ-CP</p><p>• Lưu trữ và ký số tài liệu điện tử</p></div></div></div>`;
  return `<div class="dr-tools">${['transform', 'linecolor', 'shapes', 'fontwork', 'image'].map(id => icon(id, false)).join('')}</div><div class="dr-stage"><div class="dr-page"><svg viewBox="0 0 300 200" width="300" height="200" aria-hidden="true"><rect x="105" y="14" width="90" height="34" rx="4" fill="#dbe9f6" stroke="#2a6db0"/><text x="150" y="35" text-anchor="middle" font-size="11" font-family="Noto Sans,sans-serif">Giám đốc</text><path d="M150 48v18M60 66h180M60 66v14M150 66v14M240 66v14" stroke="#555" fill="none"/><rect x="18" y="80" width="84" height="32" rx="4" fill="#e7f3e2" stroke="#3d8a2f"/><text x="60" y="100" text-anchor="middle" font-size="10" font-family="Noto Sans,sans-serif">Phòng Hành chính</text><rect x="108" y="80" width="84" height="32" rx="4" fill="#e7f3e2" stroke="#3d8a2f"/><text x="150" y="100" text-anchor="middle" font-size="10" font-family="Noto Sans,sans-serif">Phòng Kế toán</text><rect x="198" y="80" width="84" height="32" rx="4" fill="#e7f3e2" stroke="#3d8a2f"/><text x="240" y="100" text-anchor="middle" font-size="10" font-family="Noto Sans,sans-serif">Phòng Kỹ thuật</text><text x="150" y="160" text-anchor="middle" font-size="12" font-weight="700" font-family="Noto Sans,sans-serif">SƠ ĐỒ TỔ CHỨC</text></svg></div></div>`; }
function statusHTML(app){ return app === 'sheets' ? '<span>Trang tính 1 trên 1</span><span>Mặc định</span><span>Việt</span><span class="msg" aria-live="polite"></span><span>Trung bình: ; Tổng: 0</span><span class="zoom">100%</span>'
  : app === 'slides' ? '<span>Trang chiếu 1 trên 3</span><span>Mặc định</span><span>Việt</span><span class="msg" aria-live="polite"></span><span class="zoom">106%</span>'
  : '<span>Trang 1 trên 1</span><span>Mặc định</span><span>Việt</span><span class="msg" aria-live="polite"></span><span class="zoom">52%</span>'; }

/* ---------- One simulated HST window ---------- */
function createWindow(host, opt){
  const W0 = opt.width || 1366;
  const root = document.createElement('div');
  root.className = 'hw' + (opt.compact ? ' compact' : '');
  root.setAttribute('role', 'group');
  host.appendChild(root);
  const $ = s => root.querySelector(s);
  const S = {W: W0, app: opt.app || 'sheets', tab: 'home', mode: 'full', overlay: false, states: {}, used: 0, avail: 0, bannerIdx: opt.bannerStart || 0};
  const cache = {};
  /* several windows share the page: point the render globals at this window's app before any work */
  function ctx(){ APP = S.app; CMD = buildCmd(S.app); TABS = APPS[S.app].tabs; }
  function frame(){
    const a = APPS[S.app]; ctx();
    root.setAttribute('aria-label', 'Cửa sổ ' + a.name + ' mô phỏng');
    const qat = ['newdoc', 'open', 'save', 'undo', 'redo', 'print'].map(id => { const c = CMD[id];
      return `<button class="hw-qb${c.dis ? ' dis' : ''}" data-cmd="${id}" aria-label="${esc(c.n)}">${icon(id, false)}${c.m ? '<span class="car"></span>' : ''}</button>`; }).join('');
    const tabs = a.row.map(([id, n]) => `<button class="hw-tab" role="tab" data-tab="${id}" aria-selected="${id === S.tab}">${esc(n)}</button>`).join('');
    root.innerHTML = `
      <div class="hw-title"><div class="ti-app"><span style="background:${a.color}">${a.letter}</span></div><div class="ti-name">${esc(a.doc)}</div><div class="ti-ctl">&#8212;</div><div class="ti-ctl">&#9744;</div><div class="ti-ctl">&#10005;</div></div>
      <div class="hw-top" style="position:relative">
        <div class="hw-tabrow"><div class="hw-qat">${qat}</div><button class="hw-file" data-file>Tệp tin</button><div class="hw-tabs" role="tablist" aria-label="Các thẻ lệnh">${tabs}</div>
          <div class="hw-search" data-cmd="search">${ICONS.S.recsearch ? `<img src="${ICONS.S.recsearch}" width="14" height="14" alt="">` : ''}<span>Tìm tính năng... (Alt+Q)</span></div><button class="hw-burger" aria-label="Menu"><i></i></button></div>
        <div class="hw-body"><div class="hw-panel"><div class="hw-groups" data-main></div><button class="hw-collapse" data-collapse aria-label="Thu gọn thanh công cụ (Ctrl+F1)" title="Thu gọn thanh công cụ (Ctrl+F1)"><span class="chev-up"></span></button></div></div>
        <div class="hw-quick" data-quick></div>
        <div class="hw-bs-head"><button class="hw-back" data-back aria-label="Quay lại tài liệu">&#8592;</button><div><h3>Chào buổi chiều</h3><small>Tệp tin · Không tên 1</small></div></div>
        <div class="hw-overlay" data-overlay><div class="hw-panel"><div class="hw-groups" data-ov></div><button class="hw-pin" data-pin aria-label="Ghim thanh công cụ (Ctrl+F1)" title="Ghim thanh công cụ (Ctrl+F1)"><span class="chev-dn"></span></button></div></div>
      </div>
      <div class="hw-doctabs"><div class="hw-dt">Trang bắt đầu <span class="x">&#215;</span></div><div class="hw-dt on">Không tên 1 <span class="x">&#215;</span></div><div class="hw-dt-add">+</div></div>
      <div class="hw-doc app-${S.app}"><div class="hw-doc-main">${docHTML(S.app)}</div>
        <div class="hw-side">${['sidebar', 'gallery', 'image', 'find'].map(id => icon(id, false)).join('')}</div></div>
      <div class="hw-bs-main"><nav class="hw-bs-nav" aria-label="Trang Tệp tin"></nav><div class="hw-bs-body">
        <h5>Tạo mới</h5>
        <div class="hw-tpls"><button class="hw-tpl"><span class="th"></span>${S.app === 'sheets' ? 'Bảng tính trống' : S.app === 'slides' ? 'Bản trình chiếu trống' : 'Bản vẽ trống'}</button><span class="hw-more">Thêm mẫu →</span></div>
        <div class="hw-recent"><span>Gần đây</span><span>Đã ghim</span></div>
        <div style="font-size:12.5px;margin-top:8px;color:#333">Chưa có tệp gần đây.</div>
        <div class="hw-bs-foot"><span>Esc hoặc bấm ← để quay lại tài liệu</span><span>Alt+F</span></div>
      </div></div>
      <div class="hw-status">${statusHTML(S.app)}</div>
      <div class="hw-banner" tabindex="0" role="link"><img class="front" alt=""><img class="back" alt=""></div>
      <div class="hw-pop" data-pop></div>
      <div class="hw-tip" role="tooltip"></div>
      <div class="hw-measure" aria-hidden="true"></div>`;
    const navItems = [['', 'Trang chủ', 1], ['newdoc', 'Mới'], ['open', 'Mở'], '-', ['', 'Thông tin'], ['save', 'Lưu'], ['saveas', 'Lưu thành'], ['print', 'In'], ['exportdirecttopdf', 'Xuất PDF'], ['signature', 'Ký số'], ['closedoc', 'Đóng'], 'sp', ['', 'Giới thiệu HST Office'], ['optionstreedialog', 'Tùy chọn']];
    $('.hw-bs-nav').innerHTML = navItems.map(x => x === '-' ? '<hr>' : x === 'sp' ? '<span class="sp"></span>' : `<button class="${x[2] ? 'on' : ''}">${ICONS.S[x[0]] ? `<img class="ph" src="${ICONS.S[x[0]]}" alt="">` : '<span class="ph"></span>'}${esc(x[1])}</button>`).join('');
    bindBanner(); }
  function measure(tabId, g, st){ const key = S.app + ':' + tabId + ':' + g.id + ':' + st; if (cache[key]) return cache[key];
    const m = $('.hw-measure'); m.innerHTML = groupHTML(g, st);
    const k = root.getBoundingClientRect().width / root.offsetWidth || 1;
    const w = m.firstElementChild.getBoundingClientRect().width / k; m.innerHTML = '';
    return (cache[key] = w); }
  /* Ladder: start every group at its first state, then apply the tab's steps in order until the groups fit (one group changes per step). */
  function solve(tabId, avail){ const t = TABS[tabId]; const st = {}; t.groups.forEach(g => st[g.id] = g.ladder[0]);
    const total = () => t.groups.reduce((a, g) => a + measure(tabId, g, st[g.id]), 0);
    let sum = total(); const done = [];
    for (const [gid, to] of t.steps) { if (sum <= avail) break; const g = t.groups.find(x => x.id === gid); if (!g) continue;
      if (g.ladder.indexOf(to) > g.ladder.indexOf(st[gid]) && measure(tabId, g, to) < measure(tabId, g, st[gid])) { done.push([g, st[gid], to]); st[gid] = to; sum = total(); } }
    /* Refill (as the product's ladder refill): walk the taken steps back, newest first, and undo any that still fits, so the groups use the room left. */
    for (let i = done.length - 1; i >= 0; i--) { const [g, from, to] = done[i]; if (st[g.id] !== to) continue;
      const grow = measure(tabId, g, from) - measure(tabId, g, to); if (sum + grow <= avail) { st[g.id] = from; sum += grow; } }
    return {st, sum}; }
  function renderGroups(el, tabId, avail){ const r = solve(tabId, avail); const t = TABS[tabId];
    el.innerHTML = t.groups.map(g => groupHTML(g, r.st[g.id])).join(''); return r; }
  function layout(){
    ctx();
    root.style.width = S.W + 'px';
    root.classList.toggle('mode-collapsed', S.mode === 'collapsed');
    root.classList.toggle('mode-backstage', S.mode === 'backstage');
    root.classList.toggle('overlay-open', S.overlay);
    const fullZone = bannerFull(S.W).w + GAP_RIGHT * 2;
    const colZone = BANNER_COLLAPSED.w + GAP_RIGHT * 2;
    $('.hw-panel').style.marginRight = fullZone + 'px';
    $('.hw-tabrow').style.paddingRight = (S.mode === 'collapsed' ? colZone : 6) + 'px';
    $('.hw-quick').style.marginRight = colZone + 'px';
    $('.hw-bs-head').style.paddingRight = fullZone + 'px';
    const availFull = S.W - fullZone - 4 - COLLAPSE_W;
    const r = renderGroups($('[data-main]'), S.tab, availFull);
    S.states = r.st; S.used = r.sum; S.avail = availFull;
    const ov = $('[data-overlay]'); const ovW = S.W - colZone; ov.style.width = ovW + 'px'; ov.style.top = TAB_H + 'px';
    if (S.mode === 'collapsed') { const r2 = renderGroups($('[data-ov]'), S.tab, ovW - 4 - COLLAPSE_W); if (S.overlay) { S.states = r2.st; S.used = r2.sum; S.avail = ovW - 4 - COLLAPSE_W; } }
    renderQuick();
    root.querySelectorAll('.hw-tab').forEach(b => b.setAttribute('aria-selected', String(b.dataset.tab === S.tab)));
    placeBanner();
    closePop(); hideTip();
    opt.onLayout && opt.onLayout(S);
  }
  function placeBanner(){ const b = $('.hw-banner'); const top0 = opt.compact ? 0 : TITLE_H;
    let g, top;
    if (S.mode === 'collapsed') { g = BANNER_COLLAPSED; top = top0 + Math.round((TAB_H + QUICK_H - g.h) / 2); }
    else { g = bannerFull(S.W); top = top0 + TAB_H + 3 + Math.round((PANEL_H - g.h) / 2); }
    Object.assign(b.style, {width: g.w + 'px', height: g.h + 'px', top: top + 'px', right: GAP_RIGHT + 'px'}); }
  /* Quick row of the compact band: the tab's own row from quick-rows.json when the product has one, else each group's main command (up to 10). */
  function renderQuick(){ const t = TABS[S.tab]; const ids = t.quick || t.groups.map(g => g.icon).filter(id => CMD[id]).slice(0, 10);
    $('[data-quick]').innerHTML = ids.map(id => id === '|' ? '<span class="hw-qsep"></span>' : `<button class="hw-qr" data-cmd="${id}">${icon(id, false)}<span>${esc(CMD[id].n)}</span></button>`).join('') +
      '<button class="hw-expand" data-pin aria-label="Hiện đầy đủ thanh công cụ (Ctrl+F1)" title="Hiện đầy đủ thanh công cụ (Ctrl+F1)"><span class="chev-dn"></span></button>'; }

  /* banner rotation: every 6 s, 300 ms cross-fade, paused on hover or focus (as the real widget) */
  let paused = false, fImg, bImg;
  function showBanner(i, instant){ S.bannerIdx = i; const bn = BANNERS[i];
    $('.hw-banner').setAttribute('aria-label', 'Giải pháp HASON TECH: ' + bn.name + '. Tìm hiểu thêm');
    if (instant) { fImg.src = bn.src; return; }
    bImg.src = bn.src; bImg.style.opacity = '1'; fImg.style.opacity = '0';
    setTimeout(() => { fImg.src = bn.src; fImg.style.opacity = '1'; bImg.style.opacity = '0'; }, 320); }
  function bindBanner(){ fImg = $('.hw-banner .front'); bImg = $('.hw-banner .back'); showBanner(S.bannerIdx, true);
    const bEl = $('.hw-banner');
    ['mouseenter', 'focus'].forEach(e => bEl.addEventListener(e, () => paused = true));
    ['mouseleave', 'blur'].forEach(e => bEl.addEventListener(e, () => paused = false)); }
  setInterval(() => { if (!paused && !document.hidden) showBanner((S.bannerIdx + 1) % BANNERS.length); }, 6000);

  let msgT; function say(t){ const m = $('.hw-status .msg'); if (!m) return; m.textContent = t; clearTimeout(msgT); msgT = setTimeout(() => m.textContent = '', 2600); }

  /* tooltip: name in bold, shortcut, one Vietnamese sentence; shown under the edge of the command area */
  let tipT;
  function showTip(el){ ctx(); const tip = $('.hw-tip'); const id = el.dataset.cmd; const c = CMD[id]; if (!c || !el.isConnected || el.classList.contains('open')) return;
    tip.innerHTML = `<b>${esc(c.n)}</b>${c.k ? `<span class="k">(${esc(c.k)})</span>` : ''}${c.d ? `<p>${esc(c.d)}</p>` : ''}`;
    const rr = root.getBoundingClientRect(), er = el.getBoundingClientRect(); const scale = rr.width / root.offsetWidth || 1;
    const inTabRow = !!el.closest('.hw-tabrow'); const inQuick = !!el.closest('.hw-quick');
    let top; const base = opt.compact ? 0 : TITLE_H;
    if (inTabRow) top = base + TAB_H + 2;
    else if (el.closest('[data-overlay]')) top = base + TAB_H + BODY_H + 4;
    else if (inQuick) top = base + TAB_H + QUICK_H + 2;
    else top = base + TAB_H + BODY_H + 2;
    let left = (er.left - rr.left) / scale; tip.classList.add('show'); const tw = tip.offsetWidth;
    left = Math.max(4, Math.min(left, S.W - tw - 4)); tip.style.left = left + 'px'; tip.style.top = top + 'px'; }
  function hideTip(){ clearTimeout(tipT); const tip = $('.hw-tip'); tip && tip.classList.remove('show'); }
  root.addEventListener('mouseover', e => { const el = e.target.closest('[data-cmd]'); if (!el || !el.dataset.cmd) return; clearTimeout(tipT); tipT = setTimeout(() => showTip(el), 450); });
  root.addEventListener('mouseout', e => { const el = e.target.closest('[data-cmd]'); if (el && !el.contains(e.relatedTarget)) hideTip(); });
  root.addEventListener('focusin', e => { const el = e.target.closest('[data-cmd]'); if (el && el.matches(':focus-visible')) showTip(el); });
  root.addEventListener('focusout', hideTip);
  root.addEventListener('mouseleave', hideTip);

  /* folded-group popup */
  function closePop(){ const pop = $('[data-pop]'); if (!pop) return; pop.classList.remove('open'); pop.innerHTML = ''; root.querySelectorAll('.hw-fold.open').forEach(b => b.classList.remove('open')); }
  function openPop(btn){ ctx(); const pop = $('[data-pop]'); const gid = btn.dataset.fold; const g = TABS[S.tab].groups.find(x => x.id === gid); if (!g) return;
    if (btn.classList.contains('open')) { closePop(); return; }
    closePop(); btn.classList.add('open'); pop.innerHTML = groupHTML(g, g.ladder[0]); pop.classList.add('open');
    const rr = root.getBoundingClientRect(), br = btn.getBoundingClientRect(); const scale = rr.width / root.offsetWidth || 1;
    let left = (br.left - rr.left) / scale; const pw = pop.offsetWidth; left = Math.max(4, Math.min(left, S.W - pw - 4));
    pop.style.left = left + 'px'; pop.style.top = ((br.bottom - rr.top) / scale + 2) + 'px'; }

  function setMode(m){ if (S.mode === m) return; S.overlay = false; S.mode = m; layout(); opt.onMode && opt.onMode(S); }
  function toggleCollapse(){ if (S.mode === 'backstage') S.mode = 'full'; setMode(S.mode === 'collapsed' ? 'full' : 'collapsed'); say(S.mode === 'collapsed' ? 'Đã thu gọn thanh công cụ (Ctrl+F1 để mở lại)' : 'Đã ghim thanh công cụ'); }
  function setOverlay(on){ S.overlay = on; layout(); opt.onMode && opt.onMode(S); }

  root.addEventListener('click', e => {
    ctx(); const t = e.target;
    const tab = t.closest('.hw-tab');
    if (tab) { const id = tab.dataset.tab;
      if (S.mode === 'backstage') { S.mode = 'full'; }
      if (S.mode === 'collapsed') { if (S.overlay && S.tab === id) { setOverlay(false); return; } S.tab = id; setOverlay(true); return; }
      S.tab = id; layout(); opt.onMode && opt.onMode(S); return; }
    if (t.closest('[data-file]')) { setMode(S.mode === 'backstage' ? 'full' : 'backstage'); return; }
    if (t.closest('[data-back]')) { setMode('full'); return; }
    if (t.closest('[data-collapse]')) { setMode('collapsed'); return; }
    if (t.closest('[data-pin]')) { setMode('full'); return; }
    const fold = t.closest('[data-fold]'); if (fold) { openPop(fold); return; }
    const l = t.closest('[data-launch]'); if (l) { say('Mở hộp thoại ' + (TABS[S.tab].groups.find(g => g.id === l.dataset.launch) || {}).name); return; }
    if (t.closest('.hw-banner')) { say('Mở trang giới thiệu ' + BANNERS[S.bannerIdx].name + ' trong trình duyệt'); return; }
    const c = t.closest('[data-cmd]');
    if (c && CMD[c.dataset.cmd]) { say('Lệnh: ' + CMD[c.dataset.cmd].n); hideTip();
      if (S.overlay) setOverlay(false); if (c.closest('[data-pop]')) closePop(); return; }
    if (!t.closest('[data-pop]')) closePop();
    if (S.overlay && !t.closest('[data-overlay]') && !t.closest('.hw-tabrow')) setOverlay(false);
  });
  root.addEventListener('dblclick', e => { if (e.target.closest('.hw-tab')) { setMode(S.mode === 'collapsed' ? 'full' : 'collapsed'); } });

  frame(); layout();
  return {root, S,
    setWidth(w){ S.W = w; layout(); },
    setApp(app, tab){ S.app = app; S.tab = tab || 'home'; S.overlay = false; if (S.mode === 'backstage') S.mode = 'full'; frame(); layout(); opt.onMode && opt.onMode(S); },
    toggleCollapse, setMode, setOverlay, layout,
    showTab(id){ S.tab = id; layout(); },
    escape(){ const pop = $('[data-pop]'); if (pop.classList.contains('open')) { closePop(); return true; } if (S.overlay) { setOverlay(false); return true; } if (S.mode === 'backstage') { setMode('full'); return true; } return false; },
    resetCache(){ for (const k in cache) delete cache[k]; layout(); },
    closePop};
}

/* ---------- Page wiring ---------- */
const fmt = n => n.toLocaleString('vi-VN', {maximumFractionDigits: 1});
let main, afters = [];
function readout(S){
  const bw = S.mode === 'collapsed' ? BANNER_COLLAPSED : bannerFull(S.W);
  const modeName = S.mode === 'backstage' ? 'Trang Tệp tin' : S.mode === 'collapsed' ? (S.overlay ? 'thu gọn, thanh công cụ nổi' : 'thu gọn (dải 80 px)') : 'đầy đủ';
  document.getElementById('readout').innerHTML =
    `<span>Ứng dụng <b>${APPS[S.app].name}</b></span><span>Cửa sổ <b>${S.W} px</b></span><span>Chế độ <b>${modeName}</b></span><span>Banner <b>${bw.w} × ${bw.h} px</b></span>` +
    (S.mode === 'backstage' || (S.mode === 'collapsed' && !S.overlay) ? '' :
    `<span>Chỗ cho nhóm <b>${fmt(S.avail)} px</b></span><span>Đã dùng <b>${fmt(S.used / S.avail * 100)} %</b></span>`);
  const t = APPS[S.app].tabs[S.tab];
  document.getElementById('chips').innerHTML = (S.mode === 'backstage' || (S.mode === 'collapsed' && !S.overlay)) ? '' :
    `<span class="chip"><b>${esc(t.label)}</b></span>` + t.groups.map(g => `<span class="chip">${esc(g.name)} <span class="st st-${S.states[g.id]}">${S.states[g.id]}</span></span>`).join('');
  document.querySelectorAll('[data-notes]').forEach(n => n.hidden = n.dataset.notes !== S.app);
}
function syncControls(S){
  document.querySelectorAll('[data-w]').forEach(b => b.setAttribute('aria-pressed', String(+b.dataset.w === S.W)));
  document.querySelectorAll('[data-app]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.app === S.app)));
  document.getElementById('wRange').value = S.W; document.getElementById('wOut').textContent = S.W + ' px';
  document.getElementById('collapseBtn').setAttribute('aria-pressed', String(S.mode === 'collapsed'));
  document.getElementById('fileBtn').setAttribute('aria-pressed', String(S.mode === 'backstage'));
  readout(S);
}
function fitAll(){ document.querySelectorAll('[data-fit]').forEach(f => { const inner = f.firstElementChild; const s = Math.min(1, f.clientWidth / 1366);
  inner.style.transform = `scale(${s})`; f.style.height = (inner.offsetHeight * s) + 'px'; }); }
function store(k, v){ try { localStorage.setItem(k, v); } catch (e) {} }
function load(k){ try { return localStorage.getItem(k); } catch (e) { return null; } }
function init(){
  const app0 = (location.hash.match(/app=(\w+)/) || [])[1];
  main = createWindow(document.getElementById('mainHost'), {width: 1366, app: APPS[app0] ? app0 : 'sheets', bannerStart: 0, onLayout: syncControls, onMode: syncControls});
  Object.keys(APPS).forEach((a, i) => afters.push(createWindow(document.getElementById('after-' + a), {width: 1366, app: a, compact: true, bannerStart: i + 1})));
  main.root.classList.add('show-badges');
  document.querySelectorAll('[data-app]').forEach(b => b.addEventListener('click', () => main.setApp(b.dataset.app)));
  document.querySelectorAll('[data-w]').forEach(b => b.addEventListener('click', () => main.setWidth(+b.dataset.w)));
  const range = document.getElementById('wRange'); let raf = 0;
  range.addEventListener('input', () => { cancelAnimationFrame(raf); raf = requestAnimationFrame(() => main.setWidth(+range.value)); });
  document.getElementById('collapseBtn').addEventListener('click', () => main.toggleCollapse());
  document.getElementById('fileBtn').addEventListener('click', () => main.setMode(main.S.mode === 'backstage' ? 'full' : 'backstage'));
  document.getElementById('badgeChk').addEventListener('change', e => main.root.classList.toggle('show-badges', e.target.checked));
  document.addEventListener('keydown', e => {
    if (e.ctrlKey && (e.key === 'F1' || e.code === 'F1')) { e.preventDefault(); main.toggleCollapse(); }
    else if (e.key === 'Escape') { if (main.escape()) e.preventDefault(); }
  });
  document.addEventListener('click', e => { if (!main.root.contains(e.target) && main.S.overlay) main.setOverlay(false); });
  fitAll(); window.addEventListener('resize', fitAll);
  syncControls(main.S);
}
/* theme toggle: auto → light → dark */
(function(){ const btn = document.getElementById('themeBtn'); const names = {auto: 'tự động', light: 'sáng', dark: 'tối'};
  function apply(t){ if (t === 'auto') document.documentElement.removeAttribute('data-theme'); else document.documentElement.setAttribute('data-theme', t); btn.textContent = 'Giao diện: ' + names[t]; }
  let cur = load('hst-ribbon-mock-theme') || 'auto'; if (!names[cur]) cur = 'auto'; apply(cur);
  btn.addEventListener('click', () => { cur = cur === 'auto' ? 'light' : cur === 'light' ? 'dark' : 'auto'; apply(cur); store('hst-ribbon-mock-theme', cur); }); })();
/* lay out after the web fonts load, so measured widths match what is drawn */
let started = false;
function start(){ if (started) return; started = true; init(); }
if (document.fonts && document.fonts.ready) { Promise.race([document.fonts.ready, new Promise(r => setTimeout(r, 2500))]).then(start); } else start();
if (document.fonts) document.fonts.addEventListener('loadingdone', () => { if (started) { main.resetCache(); afters.forEach(a => a.resetCache()); fitAll(); } });
