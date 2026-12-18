/* ---------- Geometry (px): same numbers as the approved Writer mockup ---------- */
const TITLE_H = 30, TAB_H = 35, BODY_H = 112, PANEL_H = 106, QUICK_H = 45, GAP_RIGHT = 8, COLLAPSE_W = 20; // COLLAPSE_W: the last caption never runs under the ˄ button (same as the Sheets page)
function bannerFull(W){ const w = W <= 1440 ? 260 : Math.min(360, 260 + (W - 1440) * 100 / 480); return {w: Math.round(w), h: Math.round(w * 104 / 360)}; }
const BANNER_COLLAPSED = {w: 260, h: 75};

/* ---------- KeyTips and shortcuts: looked up in the embedded project data, never typed by hand ---------- */
/* KeyTip = letter of the matching control of the reference suite (REF_KT[reference tab][control name]). */
function keytip(tabId, id){ const t = TABS[tabId]; const name = t && (REF[tabId] || {})[id]; return name ? ((REF_KT[t.ref] || {})[name] || '') : ''; }
function shortcut(id){ const c = CMD[id]; if (!c) return ''; if (c.k) return c.k; return (SHORTCUTS[c.u] || []).join(' hoặc '); }

/* ---------- Rendering helpers ---------- */
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function icon(id, big){ const c = CMD[id]; const set = big ? ICONS.L : ICONS.S; const src = c && set[c.i]; const s = big ? (ICONS.LZ[c.i] || 24) : 16;
  const img = src ? `<img src="${src}" width="${s}" height="${s}" alt="">` : `<span style="width:${s}px;height:${s}px;display:inline-block"></span>`;
  return big ? `<span class="slot32">${img}</span>` : img; }
function twoLines(n){ const w = n.split(' '); if (w.length < 2 || n.length <= 7) return [n, ''];
  let best = null; for (let i = 1; i < w.length; i++) { const a = w.slice(0, i).join(' '), b = w.slice(i).join(' '); const m = Math.max(a.length, b.length); if (!best || m < best[2]) best = [a, b, m]; }
  return [best[0], best[1]]; }
function bigBtn(id){ const c = CMD[id]; const [l1, l2] = twoLines(c.n);
  const car = c.m ? '<span class="car"></span>' : '';
  const lbl = l2 ? `${esc(l1)}<br>${esc(l2)}${car}` : (c.m ? `${esc(l1)}<br>${car}` : esc(l1));
  return `<button class="hw-lb${c.m ? ' split' : ''}" data-cmd="${id}" aria-label="${esc(c.n)}"><span class="top">${icon(id, true)}</span><span class="bot"><span class="lbl">${lbl}</span></span></button>`; }
function smallBtn(id, label){ const c = CMD[id];
  return `<button class="hw-sb${label ? '' : ' icon'}${c.on ? ' on' : ''}" data-cmd="${id}" aria-label="${esc(c.n)}"><span class="m">${icon(id, false)}${label ? `<span>${esc(c.sl || c.n)}</span>` : ''}</span>${c.m ? '<span class="dd"><span class="car"></span></span>' : ''}</button>`; }
function grid(ids, label){ const n = ids.length, cols = Math.ceil(n / 3), per = Math.ceil(n / cols); let h = '';
  for (let c = 0; c < cols; c++) h += `<div class="hw-col">${ids.slice(c * per, c * per + per).map(id => smallBtn(id, label)).join('')}</div>`; return h; }
function rowItems(items){ return items.map(x => x === '|' ? '<span class="gap"></span>'
  : x === 'font' ? `<div class="hw-combo" data-cmd="fontname" style="width:128px"><span>Carlito</span><b><span class="chev-dn"></span></b></div>`
  : x === 'size' ? `<div class="hw-combo" data-cmd="fontsize" style="width:46px"><span>18</span><b><span class="chev-dn"></span></b></div>`
  : smallBtn(x, false)).join(''); }
/* Slide layout tile (96 px, like the Writer style tiles): a 60 x 34 slide thumbnail and a short name. */
function layoutThumb(boxes){ return `<span class="lt-slide">${boxes.map(b => `<i class="${b[4]}" style="left:${b[0]}px;top:${b[1]}px;width:${b[2]}px;height:${b[3]}px"></i>`).join('')}</span>`; }
function gallery(n, kind){ const tiles = LAYOUT_TILES;
  return `<div class="hw-gal" data-cmd="assignlayout">${tiles.slice(0, n).map((t, i) => `<button class="hw-tile lt${i === 1 ? ' sel' : ''}" data-cmd="assignlayout" data-tilename="${esc(t[1])}" aria-label="Bố cục ${esc(t[1])}">${layoutThumb(t[2])}<span class="lt-name">${esc(t[0])}</span></button>`).join('')}<div class="hw-gal-sc"><button aria-label="Hàng trước"><span class="chev-up"></span></button><button aria-label="Hàng sau"><span class="chev-dn"></span></button><button aria-label="Xem hết các bố cục"><span class="car"></span></button></div></div>`; }
function colHTML(spec){ switch (spec[0]) {
  case 'big': return bigBtn(spec[1]);
  case 'grid': return grid(spec[1], spec[2]);
  case 'rows2': return `<div class="hw-rows2">${spec[1].map(r => `<div class="hw-row">${rowItems(r)}</div>`).join('')}</div>`;
  /* col2: a column of small buttons standing on the two rows of a rows2 block in the same group (same icon top y) */
  case 'col2': return `<div class="hw-rows2 hw-col2">${spec[1].map(id => `<div class="hw-row">${smallBtn(id, spec[2])}</div>`).join('')}</div>`;
  case 'rows3': return `<div class="hw-rows3">${spec[1].map(r => `<div class="hw-row">${rowItems(r)}</div>`).join('')}</div>`;
  case 'gal': return gallery(spec[1], spec[2]); } return ''; }
function groupHTML(g, st){
  if (st === 'C') return `<div class="hw-grp st-C" data-g="${g.id}" data-state="C"><span class="badge b-C">C</span><button class="hw-fold" data-fold="${g.id}" data-cmd="${CMD[g.icon] ? g.icon : ''}" data-foldname="${esc(g.name)}" aria-haspopup="true" aria-label="${esc(g.name)}">${icon(g.icon, true)}<span class="lbl">${esc(g.name)}<span class="car"></span></span></button></div>`;
  return `<div class="hw-grp${g.launch ? ' has-launch' : ''}" data-g="${g.id}" data-state="${st}"><span class="badge b-${st}">${st}</span><div class="hw-grp-body">${g[st].map(colHTML).join('')}</div><div class="hw-cap">${esc(g.name)}${g.launch ? `<button class="hw-launch" aria-label="Mở hộp thoại ${esc(g.name)}" data-launch="${g.id}"><i></i></button>` : ''}</div></div>`; }

/* ---------- One simulated HST Slides window ---------- */
function createWindow(host, opt){
  const W0 = opt.width || 1366;
  const root = document.createElement('div');
  root.className = 'hw' + (opt.compact ? ' compact' : '');
  root.setAttribute('role', 'group');
  root.setAttribute('aria-label', 'Cửa sổ HST Slides mô phỏng');
  const qat = QAT.map(id => { const c = CMD[id];
    return `<button class="hw-qb${c.dis ? ' dis' : ''}" data-cmd="${id}" aria-label="${esc(c.n)}">${icon(id, false)}${c.m ? '<span class="car"></span>' : ''}</button>`; }).join('');
  const tabs = TAB_ROW.map(([id, n, kt]) => `<button class="hw-tab" role="tab" data-tab="${id}" data-kt="${kt}" aria-selected="${id === 'home'}">${esc(n)}</button>`).join('');
  root.innerHTML = `
    <div class="hw-title"><div class="ti-app"><span>S</span></div><div class="ti-name">Không tên 1 - HST Slides</div><div class="ti-ctl">&#8212;</div><div class="ti-ctl">&#9744;</div><div class="ti-ctl">&#10005;</div></div>
    <div class="hw-top" style="position:relative">
      <div class="hw-tabrow"><div class="hw-qat">${qat}</div><button class="hw-file" data-file data-kt="FileLabel">Tệp tin</button><div class="hw-tabs" role="tablist" aria-label="Thẻ của thanh công cụ">${tabs}</div>
        <div class="hw-search" data-cmd="search">${ICONS.S.recsearch ? `<img src="${ICONS.S.recsearch}" width="14" height="14" alt="">` : ''}<span>Tìm tính năng... (Alt+Q)</span></div><button class="hw-burger" aria-label="Menu"><i></i></button></div>
      <div class="hw-body"><div class="hw-panel"><div class="hw-groups" data-main></div><button class="hw-collapse" data-collapse aria-label="Thu gọn thanh công cụ (Ctrl+F1)" title="Thu gọn thanh công cụ (Ctrl+F1)"><span class="chev-up"></span></button></div></div>
      <div class="hw-quick" data-quick></div>
      <div class="hw-bs-head"><button class="hw-back" data-back aria-label="Quay lại bản trình chiếu">&#8592;</button><div><h3>Chào buổi chiều</h3><small>Tệp tin · Không tên 1</small></div></div>
      <div class="hw-overlay" data-overlay><div class="hw-panel"><div class="hw-groups" data-ov></div><button class="hw-pin" data-pin aria-label="Ghim thanh công cụ (Ctrl+F1)" title="Ghim thanh công cụ (Ctrl+F1)"><span class="chev-dn"></span></button></div></div>
    </div>
    <div class="hw-doctabs"><div class="hw-dt">Trang bắt đầu <span class="x">&#215;</span></div><div class="hw-dt on">Không tên 1 <span class="x">&#215;</span></div><div class="hw-dt-add">+</div></div>
    <div class="hw-doc"><div class="sl-pane"><div class="sl-head">Trang chiếu <span>&#215;</span></div>
        <div class="sl-thumb on"><b>1</b><span><i style="top:7px;left:10px;right:10px;height:6px"></i><i style="top:18px;left:18px;right:18px;height:3px"></i></span></div>
        <div class="sl-thumb"><b>2</b><span><i style="top:4px;left:8px;right:8px;height:4px"></i><i style="top:12px;left:8px;right:40px;height:2px"></i><i style="top:17px;left:8px;right:30px;height:2px"></i><i style="top:22px;left:8px;right:46px;height:2px"></i></span></div></div>
      <div class="hw-doc-main sl-main"><div class="sl-slide">
        <div class="sl-ph sl-title">Kế hoạch chuyển đổi số năm 2026</div>
        <div class="sl-ph sl-sub">Ủy ban nhân dân xã Hòa Bình · Báo cáo tại hội nghị giao ban tháng 11</div>
      </div></div>
      <div class="hw-side">${['assignlayout','gallery','image','find'].map(id => icon(id, false)).join('')}</div></div>
    <div class="hw-bs-main"><nav class="hw-bs-nav" aria-label="Trang Tệp tin"></nav><div class="hw-bs-body">
      <h5>Tạo mới</h5>
      <div class="hw-tpls">
        <button class="hw-tpl"><span class="th sl16"></span>Bản trình chiếu trống</button>
        <button class="hw-tpl"><span class="th sl16"><i style="top:18px;left:14px;right:14px;height:5px;background:#1f4e79"></i><i style="top:30px;left:24px;right:24px"></i></span>Báo cáo hội nghị</button>
        <button class="hw-tpl"><span class="th sl16"><i style="top:8px;left:8px;right:40px;height:4px;background:#2e7d32"></i><i style="top:20px"></i><i style="top:27px"></i><i style="top:34px;right:30px"></i></span>Bài giảng</button>
        <span class="hw-more">Thêm mẫu →</span>
      </div>
      <div class="hw-recent"><span>Gần đây</span><span>Đã ghim</span></div>
      <div style="font-size:12.5px;margin-top:8px;color:#333">Chưa có tệp gần đây.</div>
      <div class="hw-bs-foot"><span>Esc hoặc bấm ← để quay lại bản trình chiếu</span><span>Alt+F</span></div>
    </div></div>
    <div class="hw-status"><span>Trang chiếu 1 trên 2</span><span>Mặc định</span><span>Việt</span><span class="msg" aria-live="polite"></span><span class="zoom">72%</span></div>
    <div class="hw-banner" tabindex="0" role="link"><img class="front" alt=""><img class="back" alt=""></div>
    <div class="hw-pop" data-pop></div>
    <div class="hw-tip" role="tooltip"></div>
    <div class="hw-kts" aria-hidden="true"></div>
    <div class="hw-measure" aria-hidden="true"></div>`;
  host.appendChild(root);
  const $ = s => root.querySelector(s);
  const nav = $('.hw-bs-nav');
  const navItems = [['', 'Trang chủ', 1], ['newdoc', 'Mới'], ['open', 'Mở'], '-', ['', 'Thông tin'], ['save', 'Lưu'], ['saveas', 'Lưu thành'], ['print', 'In'], ['exportdirecttopdf', 'Xuất PDF'], ['signature', 'Ký số'], ['closedoc', 'Đóng'], 'sp', ['', 'Giới thiệu HST Office'], ['optionstreedialog', 'Tùy chọn']];
  nav.innerHTML = navItems.map(x => x === '-' ? '<hr>' : x === 'sp' ? '<span class="sp"></span>' : `<button class="${x[2] ? 'on' : ''}">${ICONS.S[x[0]] ? `<img class="ph" src="${ICONS.S[x[0]]}" alt="">` : '<span class="ph"></span>'}${esc(x[1])}</button>`).join('');

  const S = {W: W0, tab: 'home', mode: 'full', overlay: false, states: {}, used: 0, avail: 0, bannerIdx: 0, keytips: false};
  const cache = {};
  function measure(tabId, g, st){ const key = tabId + ':' + g.id + ':' + st; if (cache[key]) return cache[key];
    const m = $('.hw-measure'); m.innerHTML = groupHTML(g, st);
    const k = root.getBoundingClientRect().width / root.offsetWidth || 1;
    const w = m.firstElementChild.getBoundingClientRect().width / k; m.innerHTML = '';
    return (cache[key] = w); }
  /* Width tier: the level of every group at 1366 / 1485 / 1920 px follows the measured reference (which buttons
     show a label). A window between two tiers uses the narrower one; below 1366 px it starts from the 1366 tier. */
  function tierOf(t, W){ if (!t.tiers) return {}; const ks = Object.keys(t.tiers).map(Number).sort((a, b) => a - b); let k = ks[0];
    for (const x of ks) if (W >= x) k = x; return t.tiers[k]; }
  /* Ladder: every group starts at its tier level; the tab's steps are applied in order, one group per step, until the groups fit
     (in practice only the layout gallery moves at 1366-1920 px). */
  function solve(tabId, avail){ const t = TABS[tabId]; const st = {}; const tier = tierOf(t, S.W); t.groups.forEach(g => st[g.id] = tier[g.id] || g.ladder[0]);
    const total = () => t.groups.reduce((a, g) => a + measure(tabId, g, st[g.id]), 0);
    let sum = total();
    const taken = [];
    for (const [gid, to] of t.steps) { if (sum <= avail) break; const g = t.groups.find(x => x.id === gid);
      if (g.ladder.indexOf(to) > g.ladder.indexOf(st[gid]) && measure(tabId, g, to) < measure(tabId, g, st[gid])) { taken.push([gid, st[gid], to]); st[gid] = to; sum = total(); } }
    /* Give room back (the product's "grow" order): walk the taken steps backwards, one group per step, and undo a
       step when the row still fits. A large jump (a gallery folding to its button) then leaves no idle room. */
    for (let i = taken.length - 2; i >= 0; i--) { const [gid, from, to] = taken[i]; if (st[gid] !== to) continue;
      const g = t.groups.find(x => x.id === gid); const d = measure(tabId, g, from) - measure(tabId, g, to);
      if (sum + d <= avail) { st[gid] = from; sum = total(); } }
    return {st, sum}; }
  function renderGroups(el, tabId, avail){ const r = solve(tabId, avail); const t = TABS[tabId];
    el.innerHTML = t.groups.map(g => groupHTML(g, r.st[g.id])).join(''); return r; }
  function layout(){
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
    requestAnimationFrame(renderKeytips);
    opt.onLayout && opt.onLayout(S);
  }
  function placeBanner(){ const b = $('.hw-banner'); const top0 = opt.compact ? 0 : TITLE_H;
    let g, top;
    if (S.mode === 'collapsed') { g = BANNER_COLLAPSED; top = top0 + Math.round((TAB_H + QUICK_H - g.h) / 2); }
    else { g = bannerFull(S.W); top = top0 + TAB_H + 3 + Math.round((PANEL_H - g.h) / 2); }
    Object.assign(b.style, {width: g.w + 'px', height: g.h + 'px', top: top + 'px', right: GAP_RIGHT + 'px'}); }
  function renderQuick(){ const ids = TABS[S.tab].quick;
    $('[data-quick]').innerHTML = ids.map(id => id === '|' ? '<span class="hw-qsep"></span>' : `<button class="hw-qr" data-cmd="${id}">${icon(id, false)}<span>${esc(CMD[id].n)}</span></button>`).join('') +
      '<button class="hw-expand" data-pin aria-label="Hiện đầy đủ thanh công cụ (Ctrl+F1)" title="Hiện đầy đủ thanh công cụ (Ctrl+F1)"><span class="chev-dn"></span></button>'; }

  /* KeyTips: tab letters on the tab row; with a tab chosen, the letters of its commands (keytips-office-parity.json)
     and of the group launchers (launchers.json). Commands without a letter in the data show none. */
  function renderKeytips(){ const layer = $('.hw-kts'); layer.innerHTML = ''; if (!S.keytips || S.mode === 'backstage') return;
    const rr = root.getBoundingClientRect(); const scale = rr.width / root.offsetWidth || 1; const out = [];
    const put = (el, letter) => { if (!letter || !el.offsetParent) return; const r = el.getBoundingClientRect();
      const x = (r.left + r.width / 2 - rr.left) / scale, y = (r.bottom - rr.top) / scale;
      out.push(`<span class="kt" style="left:${Math.round(x)}px;top:${Math.round(y - 9)}px">${esc(letter)}</span>`); };
    root.querySelectorAll('.hw-tabrow [data-kt]').forEach(el => put(el, KEYTIPS.tabs.impress[el.dataset.kt]));
    const scope = S.mode === 'collapsed' ? (S.overlay ? '[data-ov]' : null) : '[data-main]';
    if (scope) { const seen = new Set();
      root.querySelectorAll(scope + ' [data-cmd]').forEach(el => { const id = el.dataset.cmd; if (el.classList.contains('hw-fold') || seen.has(id) || el.classList.contains('lt')) return; const l = keytip(S.tab, id); if (l) { seen.add(id); put(el, l); } });
      root.querySelectorAll(scope + ' .hw-fold').forEach(el => { const g = TABS[S.tab].groups.find(x => x.id === el.dataset.fold); if (g && g.gk) put(el, g.gk); });
      root.querySelectorAll(scope + ' [data-launch]').forEach(el => { const g = TABS[S.tab].groups.find(x => x.id === el.dataset.launch); const l = g && LAUNCH_KT[g.launch]; if (l) put(el, l); }); }
    layer.innerHTML = out.join(''); }

  const fImg = $('.hw-banner .front'), bImg = $('.hw-banner .back'); let paused = false;
  function showBanner(i, instant){ S.bannerIdx = i; const bn = BANNERS[i];
    $('.hw-banner').setAttribute('aria-label', 'Giải pháp HASON TECH: ' + bn.name + '. Tìm hiểu thêm');
    if (instant) { fImg.src = bn.src; return; }
    bImg.src = bn.src; bImg.style.opacity = '1'; fImg.style.opacity = '0';
    setTimeout(() => { fImg.src = bn.src; fImg.style.opacity = '1'; bImg.style.opacity = '0'; }, 320); }
  showBanner(opt.bannerStart || 0, true);
  setInterval(() => { if (!paused && !document.hidden) showBanner((S.bannerIdx + 1) % BANNERS.length); }, 6000);
  const bEl = $('.hw-banner');
  ['mouseenter','focus'].forEach(e => bEl.addEventListener(e, () => paused = true));
  ['mouseleave','blur'].forEach(e => bEl.addEventListener(e, () => paused = false));

  let msgT; function say(t){ const m = $('.hw-status .msg'); if (!m) return; m.textContent = t; clearTimeout(msgT); msgT = setTimeout(() => m.textContent = '', 2600); opt.onSay && opt.onSay(t); }

  const tip = $('.hw-tip'); let tipT;
  function showTip(el){ const id = el.dataset.cmd; const c = CMD[id]; if (!c || !el.isConnected || el.classList.contains('open')) return;
    const name = el.dataset.tilename ? 'Bố cục: ' + el.dataset.tilename : el.dataset.foldname || c.n; const k = el.dataset.foldname ? '' : shortcut(id);
    tip.innerHTML = `<b>${esc(name)}</b>${k ? `<span class="k">(${esc(k)})</span>` : ''}<p>${esc(c.d)}</p>`;
    const rr = root.getBoundingClientRect(), er = el.getBoundingClientRect(); const scale = rr.width / root.offsetWidth || 1;
    const inTabRow = !!el.closest('.hw-tabrow'); const inQuick = !!el.closest('.hw-quick');
    let top; const base = opt.compact ? 0 : TITLE_H;
    if (inTabRow) top = base + TAB_H + 2;
    else if (el.closest('[data-overlay]')) top = base + TAB_H + BODY_H + 4;
    else if (inQuick) top = base + TAB_H + QUICK_H + 2;
    else top = base + TAB_H + BODY_H + 2;
    let left = (er.left - rr.left) / scale; tip.classList.add('show'); const tw = tip.offsetWidth;
    left = Math.max(4, Math.min(left, S.W - tw - 4)); tip.style.left = left + 'px'; tip.style.top = top + 'px'; }
  function hideTip(){ clearTimeout(tipT); tip.classList.remove('show'); }
  root.addEventListener('mouseover', e => { const el = e.target.closest('[data-cmd]'); if (!el || !el.dataset.cmd) return; clearTimeout(tipT); tipT = setTimeout(() => showTip(el), 450); });
  root.addEventListener('mouseout', e => { const el = e.target.closest('[data-cmd]'); if (el && !el.contains(e.relatedTarget)) hideTip(); });
  root.addEventListener('focusin', e => { const el = e.target.closest('[data-cmd]'); if (el && el.matches(':focus-visible')) showTip(el); });
  root.addEventListener('focusout', hideTip);
  root.addEventListener('mouseleave', hideTip);

  const pop = $('[data-pop]');
  function closePop(){ pop.classList.remove('open'); pop.innerHTML = ''; root.querySelectorAll('.hw-fold.open').forEach(b => b.classList.remove('open')); }
  function openPop(btn){ const gid = btn.dataset.fold; const g = TABS[S.tab].groups.find(x => x.id === gid); if (!g) return;
    if (btn.classList.contains('open')) { closePop(); return; }
    closePop(); btn.classList.add('open'); pop.innerHTML = groupHTML(g, g.ladder[0]); pop.classList.add('open');
    const rr = root.getBoundingClientRect(), br = btn.getBoundingClientRect(); const scale = rr.width / root.offsetWidth || 1;
    let left = (br.left - rr.left) / scale; const pw = pop.offsetWidth; left = Math.max(4, Math.min(left, S.W - pw - 4));
    pop.style.left = left + 'px'; pop.style.top = ((br.bottom - rr.top) / scale + 2) + 'px'; }

  function setMode(m){ if (S.mode === m) return; S.overlay = false; S.mode = m; layout(); opt.onMode && opt.onMode(S); }
  function toggleCollapse(){ if (S.mode === 'backstage') S.mode = 'full'; setMode(S.mode === 'collapsed' ? 'full' : 'collapsed'); say(S.mode === 'collapsed' ? 'Đã thu gọn thanh công cụ (Ctrl+F1 để mở lại)' : 'Đã ghim thanh công cụ'); }
  function setOverlay(on){ S.overlay = on; layout(); opt.onMode && opt.onMode(S); }

  root.addEventListener('click', e => {
    const t = e.target;
    const tab = t.closest('.hw-tab');
    if (tab) { const id = tab.dataset.tab;
      if (!id) { say('Thẻ ' + tab.textContent + ': xem danh sách nhóm và các mức ở bảng bên dưới.'); opt.onOtherTab && opt.onOtherTab(tab.textContent); return; }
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
    if (c && CMD[c.dataset.cmd]) { say('Lệnh: ' + (c.dataset.tilename ? 'Bố cục ' + c.dataset.tilename : CMD[c.dataset.cmd].n)); hideTip();
      if (c.classList.contains('lt')) { root.querySelectorAll('.hw-tile.lt').forEach(x => x.classList.toggle('sel', x.dataset.tilename === c.dataset.tilename)); }
      if (S.overlay) setOverlay(false); if (c.closest('[data-pop]')) closePop(); return; }
    if (!t.closest('[data-pop]')) closePop();
    if (S.overlay && !t.closest('[data-overlay]') && !t.closest('.hw-tabrow')) setOverlay(false);
  });
  root.addEventListener('dblclick', e => { if (e.target.closest('.hw-tab[data-tab]:not([data-tab=""])')) { setMode(S.mode === 'collapsed' ? 'full' : 'collapsed'); } });

  layout();
  return {root, S,
    setWidth(w){ S.W = w; layout(); },
    toggleCollapse, setMode, setOverlay, layout,
    showTab(id){ S.tab = id; layout(); },
    setKeytips(on){ S.keytips = on; renderKeytips(); },
    escape(){ if (S.keytips) { S.keytips = false; renderKeytips(); opt.onMode && opt.onMode(S); return true; } if (pop.classList.contains('open')) { closePop(); return true; } if (S.overlay) { setOverlay(false); return true; } if (S.mode === 'backstage') { setMode('full'); return true; } return false; },
    widths(){ const o = {}; for (const [tid, t] of Object.entries(TABS)) t.groups.forEach(g => g.ladder.forEach(st => o[tid + ':' + g.id + ':' + st] = Math.round(measure(tid, g, st)))); return o; },
    resetCache(){ for (const k in cache) delete cache[k]; layout(); },
    closePop};
}

/* ---------- Page wiring ---------- */
const fmt = n => n.toLocaleString('vi-VN', {maximumFractionDigits: 1});
let main, after;
function readout(S){
  const bw = S.mode === 'collapsed' ? BANNER_COLLAPSED : bannerFull(S.W);
  const modeName = S.mode === 'backstage' ? 'Trang Tệp tin' : S.mode === 'collapsed' ? (S.overlay ? 'thu gọn, thanh công cụ nổi' : 'thu gọn (dải 80 px)') : 'đầy đủ';
  const pct = S.used / S.avail * 100;
  document.getElementById('readout').innerHTML =
    `<span>Cửa sổ <b>${S.W} px</b></span><span>Chế độ <b>${modeName}</b></span><span>Banner <b>${bw.w} × ${bw.h} px</b></span>` +
    (S.mode === 'backstage' || (S.mode === 'collapsed' && !S.overlay) ? '' :
    `<span>Chỗ cho nhóm <b>${fmt(S.avail)} px</b></span><span>Đã dùng <b>${fmt(pct)} %</b>${pct >= 95 ? '' : ' (dưới 95 %)'}</span>`);
  const t = TABS[S.tab];
  document.getElementById('chips').innerHTML = (S.mode === 'backstage' || (S.mode === 'collapsed' && !S.overlay)) ? '' :
    `<span class="chip"><b>${esc(t.label)}</b></span>` + t.groups.map(g => `<span class="chip">${esc(g.name)} <span class="st st-${S.states[g.id]}">${S.states[g.id]}</span></span>`).join('');
}
function syncControls(S){
  document.querySelectorAll('[data-w]').forEach(b => b.setAttribute('aria-pressed', String(+b.dataset.w === S.W)));
  document.getElementById('wRange').value = S.W; document.getElementById('wOut').textContent = S.W + ' px';
  document.getElementById('collapseBtn').setAttribute('aria-pressed', String(S.mode === 'collapsed'));
  document.getElementById('fileBtn').setAttribute('aria-pressed', String(S.mode === 'backstage'));
  document.getElementById('ktBtn').setAttribute('aria-pressed', String(S.keytips));
  readout(S);
}
function fitAll(){ document.querySelectorAll('[data-fit]').forEach(f => { const inner = f.firstElementChild; const s = Math.min(1, f.clientWidth / 1366);
  inner.style.transform = `scale(${s})`; f.style.height = (inner.offsetHeight * s) + 'px'; }); }
function store(k, v){ try { localStorage.setItem(k, v); } catch (e) {} }
function load(k){ try { return localStorage.getItem(k); } catch (e) { return null; } }

function init(){
  const q = new URLSearchParams(location.search);
  main = createWindow(document.getElementById('mainHost'), {width: +(q.get('w') || 1366), bannerStart: 0, onLayout: syncControls, onMode: syncControls,
    onOtherTab: name => { const el = document.getElementById('other-tabs'); if (el) el.scrollIntoView({behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'}); }});
  after = createWindow(document.getElementById('afterHost'), {width: 1366, compact: true, bannerStart: 1});
  main.root.classList.add('show-badges');
  if (q.get('tab')) main.showTab(q.get('tab'));
  if (q.get('mode') === 'collapsed') main.toggleCollapse();
  if (q.get('mode') === 'overlay') { main.toggleCollapse(); main.setOverlay(true); }
  if (q.get('kt')) { main.setKeytips(true); syncControls(main.S); }
  document.querySelectorAll('[data-w]').forEach(b => b.addEventListener('click', () => main.setWidth(+b.dataset.w)));
  const range = document.getElementById('wRange'); let raf = 0;
  range.addEventListener('input', () => { cancelAnimationFrame(raf); raf = requestAnimationFrame(() => main.setWidth(+range.value)); });
  document.getElementById('collapseBtn').addEventListener('click', () => main.toggleCollapse());
  document.getElementById('fileBtn').addEventListener('click', () => main.setMode(main.S.mode === 'backstage' ? 'full' : 'backstage'));
  document.getElementById('ktBtn').addEventListener('click', () => { main.setKeytips(!main.S.keytips); syncControls(main.S); });
  document.getElementById('badgeChk').addEventListener('change', e => main.root.classList.toggle('show-badges', e.target.checked));
  document.addEventListener('keydown', e => {
    if (e.ctrlKey && (e.key === 'F1' || e.code === 'F1')) { e.preventDefault(); main.toggleCollapse(); }
    else if (e.key === 'Escape') { if (main.escape()) e.preventDefault(); }
  });
  document.addEventListener('click', e => { if (!main.root.contains(e.target) && main.S.overlay) main.setOverlay(false); });
  fitAll(); window.addEventListener('resize', fitAll);
  syncControls(main.S);
  window.__mock = main;
}
(function(){ const btn = document.getElementById('themeBtn'); const names = {auto: 'tự động', light: 'sáng', dark: 'tối'};
  function apply(t){ if (t === 'auto') document.documentElement.removeAttribute('data-theme'); else document.documentElement.setAttribute('data-theme', t); btn.textContent = 'Giao diện: ' + names[t]; }
  const qt = new URLSearchParams(location.search).get('theme');
  let cur = qt || load('hst-slides-mock-theme') || 'auto'; if (!names[cur]) cur = 'auto'; apply(cur);
  btn.addEventListener('click', () => { cur = cur === 'auto' ? 'light' : cur === 'light' ? 'dark' : 'auto'; apply(cur); store('hst-slides-mock-theme', cur); }); })();

let started = false;
function start(){ if (started) return; started = true; init(); }
if (document.fonts && document.fonts.ready) { Promise.race([document.fonts.ready, new Promise(r => setTimeout(r, 2500))]).then(start); } else start();
if (document.fonts) document.fonts.addEventListener('loadingdone', () => { if (started) { main.resetCache(); after.resetCache(); fitAll(); } });
