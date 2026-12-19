/* 航海日志 v2.1 · 公网样刊实时稿箱（只读公开状态，不展示未入刊原文，无外部依赖） */
(function () {
  'use strict';
  if (window.__logbookLiveMounted) return;
  var main = document.querySelector('main') || document.body;
  if (!main) return;
  window.__logbookLiveMounted = true;

  var css = [
    '.lbin-section{max-width:1280px;margin:0 auto;padding:42px clamp(16px,4vw,40px) 0;position:relative;z-index:2;}',
    '.lbin-fleet{position:relative;display:flex;align-items:center;gap:11px;margin:0 0 12px;padding:9px 14px 9px 11px;border-radius:15px;border:1px solid rgba(242,200,121,.24);background:linear-gradient(100deg,rgba(242,200,121,.105),rgba(127,227,224,.045) 58%,rgba(255,255,255,.018));overflow:hidden;box-shadow:0 16px 30px -25px rgba(0,0,0,.9);}',
    '.lbin-fleet::after{content:"";position:absolute;right:-20px;top:-36px;width:140px;height:100px;border-radius:50%;background:radial-gradient(ellipse,rgba(127,227,224,.12),transparent 68%);pointer-events:none;}',
    '.lbin-fleet-flag{flex:none;width:37px;height:37px;border-radius:11px;display:flex;align-items:center;justify-content:center;border:1px solid rgba(242,200,121,.26);background:radial-gradient(circle at 32% 26%,rgba(242,200,121,.18),rgba(127,227,224,.06));}',
    '.lbin-fleet-flag svg{display:block;width:28px;height:28px;}',
    '.lbin-fleet-copy{min-width:0;}',
    '.lbin-fleet small{display:block;font-family:var(--font-mono);font-size:7.5px;font-weight:700;letter-spacing:.2em;color:#e8bf78;line-height:1.5;}',
    '.lbin-fleet strong{display:block;margin-top:2px;font-family:var(--font-serif);font-size:13px;font-weight:900;letter-spacing:.065em;line-height:1.55;color:#f8e8c3;overflow-wrap:anywhere;}',
    '.lbin-fleet strong em{font-style:normal;color:#91e2dc;}',
    '.lbin-fleet-tag{margin-left:auto;flex:none;padding-left:13px;border-left:1px solid rgba(242,200,121,.21);font-family:var(--font-serif);font-weight:900;font-size:12px;letter-spacing:.17em;color:#f5d48a;white-space:nowrap;}',
    '.lbin-shell{position:relative;overflow:hidden;border-radius:24px;border:1px solid rgba(242,200,121,.28);background:radial-gradient(ellipse 62% 120% at 0% 0%,rgba(127,227,224,.11),transparent 62%),radial-gradient(ellipse 55% 100% at 100% 100%,rgba(242,200,121,.09),transparent 68%),linear-gradient(155deg,rgba(15,49,64,.86),rgba(8,29,42,.9));box-shadow:0 30px 60px -36px rgba(0,0,0,.9),0 1px 0 rgba(255,255,255,.06) inset;padding:clamp(20px,2.7vw,30px) clamp(17px,2.8vw,32px) clamp(16px,2vw,22px);color:#e6dfcb;transition:border-color .35s,box-shadow .35s;}',
    '.lbin-section.lbin-refresh .lbin-shell{border-color:rgba(127,227,224,.62);box-shadow:0 0 42px -12px rgba(127,227,224,.36),0 30px 60px -36px rgba(0,0,0,.9);}',
    '.lbin-top{display:flex;align-items:flex-start;justify-content:space-between;gap:22px;flex-wrap:wrap;}',
    '.lbin-intro{flex:1 1 420px;min-width:0;}',
    '.lbin-eyebrow{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:0;font-family:var(--font-mono,"Cascadia Mono",Consolas,monospace);font-size:10px;font-weight:700;letter-spacing:.22em;color:#f2c879;}',
    '.lbin-dot{display:inline-block;flex:none;width:7px;height:7px;border-radius:50%;background:#7ed9a3;box-shadow:0 0 10px #7ed9a3;animation:lbinPulse 1.9s ease-in-out infinite;}',
    '@keyframes lbinPulse{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.4;transform:scale(.78)}}',
    '.lbin-sync{font-size:8.5px;letter-spacing:.09em;color:#8fb5b5;border:1px solid rgba(127,227,224,.23);background:rgba(127,227,224,.06);border-radius:999px;padding:2px 8px;}',
    '.lbin-title{margin:9px 0 0;font-family:var(--font-serif,"Songti SC",serif);font-weight:900;font-size:clamp(25px,3.2vw,38px);line-height:1.32;letter-spacing:.055em;color:#fff1d3;text-shadow:0 3px 14px rgba(0,0,0,.3);}',
    '.lbin-sub{margin:8px 0 0;max-width:700px;font-family:var(--font-sans,"Microsoft YaHei",sans-serif);font-size:12.5px;line-height:1.85;color:#9ebbb9;letter-spacing:.025em;}',
    '.lbin-stats{flex:none;display:flex;gap:0;align-items:center;border:1px solid rgba(255,255,255,.09);border-radius:16px;background:rgba(0,0,0,.17);padding:10px 5px;min-width:min(100%,310px);}',
    '.lbin-stat{flex:1;text-align:center;padding:0 11px;min-width:70px;}.lbin-stat+.lbin-stat{border-left:1px solid rgba(255,255,255,.085);}',
    '.lbin-stat b{display:block;font-family:var(--font-serif,"Songti SC",serif);font-size:clamp(25px,2.8vw,35px);line-height:1.1;font-weight:900;color:#fff0d0;font-variant-numeric:tabular-nums;}',
    '.lbin-stat:nth-child(2) b{color:#9de7b8;}.lbin-stat:nth-child(3) b{color:#ffd684;}',
    '.lbin-stat span{display:block;margin-top:4px;font-family:var(--font-sans);font-size:9.5px;letter-spacing:.07em;color:#8fadaf;white-space:nowrap;}',
    '.lbin-edition{display:flex;align-items:center;gap:8px 14px;flex-wrap:wrap;margin-top:17px;padding:9px 13px;border-radius:11px;border:1px solid rgba(242,200,121,.17);background:rgba(242,200,121,.055);font-family:var(--font-sans);font-size:11px;line-height:1.6;color:#b9c7b5;letter-spacing:.035em;}',
    '.lbin-edition .lbin-stamp{display:inline-flex;align-items:center;gap:6px;font-family:var(--font-serif);font-weight:900;font-size:13px;color:#ffe2a1;letter-spacing:.07em;}',
    '.lbin-edition .lbin-ed-theme{color:#a9c3c2;font-style:normal;}',
    '.lbin-edition .lbin-ed-count{margin-left:auto;color:#9edcb8;font-weight:700;white-space:nowrap;}',
    '.lbin-quality{display:flex;align-items:center;gap:6px;flex-basis:100%;margin-top:1px;padding-top:7px;border-top:1px dashed rgba(127,227,224,.15);font-family:var(--font-sans);font-size:10px;line-height:1.7;color:#9fdccf;letter-spacing:.03em;}',
    '.lbin-quality[hidden]{display:none;}',
    '.lbin-quality .lbin-tick{flex:none;display:inline-flex;align-items:center;justify-content:center;width:15px;height:15px;border-radius:50%;background:rgba(127,227,224,.13);border:1px solid rgba(127,227,224,.32);color:#9df0de;font-family:var(--font-mono,Consolas,monospace);font-size:9px;font-weight:900;}',
    '.lbin-blockhead{display:flex;align-items:baseline;gap:9px;flex-wrap:wrap;margin:20px 0 9px;}',
    '.lbin-blockhead h3{margin:0;font-family:var(--font-serif);font-weight:900;font-size:16px;letter-spacing:.09em;color:#f8e8bf;}',
    '.lbin-blockhead .lbin-blockhint{font-family:var(--font-sans);font-size:10px;letter-spacing:.04em;color:#7fa1a4;}',
    '.lbin-blockhead .lbin-countchip{margin-left:auto;font-family:var(--font-mono,Consolas,monospace);font-size:9.5px;font-weight:700;color:#ffdf9d;background:rgba(242,200,121,.1);border:1px solid rgba(242,200,121,.24);border-radius:999px;padding:2px 9px;white-space:nowrap;}',
    '.lbin-pending{display:grid;gap:9px;}',
    '.lbin-pcard{position:relative;display:flex;align-items:center;gap:11px;padding:11px 13px;border-radius:14px;border:1px solid rgba(242,200,121,.25);background:linear-gradient(105deg,rgba(242,200,121,.105),rgba(255,255,255,.03) 60%);box-shadow:0 14px 26px -22px rgba(0,0,0,.9);overflow:hidden;animation:lbinArrive .45s ease both;}',
    '@keyframes lbinArrive{from{opacity:0;transform:translateY(7px)}to{opacity:1;transform:translateY(0)}}',
    '.lbin-pcard.isfresh{border-color:rgba(127,227,224,.7);box-shadow:0 0 22px -5px rgba(127,227,224,.36);}',
    '.lbin-pcard::before{content:"";position:absolute;left:0;top:0;bottom:0;width:3px;background:linear-gradient(180deg,#ffe6a6,#eeb65f);border-radius:3px;}',
    '.lbin-tag{flex:none;display:inline-flex;align-items:center;justify-content:center;min-width:39px;padding:4px 7px;border-radius:8px;border:1px solid rgba(242,200,121,.34);background:rgba(242,200,121,.11);color:#ffe2a1;font-family:var(--font-mono,Consolas,monospace);font-size:10px;font-weight:800;letter-spacing:.03em;}',
    '.lbin-pmain{flex:1;min-width:0;}',
    '.lbin-pname{display:block;font-family:var(--font-serif);font-size:17px;font-weight:900;letter-spacing:.045em;color:#fff3d7;line-height:1.35;overflow-wrap:anywhere;}',
    '.lbin-pmeta{display:flex;align-items:center;gap:6px 9px;flex-wrap:wrap;margin-top:4px;font-family:var(--font-sans);font-size:10px;color:#a7b9ad;line-height:1.5;}',
    '.lbin-pmeta .lbin-numchip{display:inline-flex;align-items:center;gap:4px;padding:1px 7px;border-radius:999px;border:1px solid rgba(127,227,224,.25);background:rgba(127,227,224,.07);color:#a5e8e4;font-weight:700;white-space:nowrap;}',
    '.lbin-wait{flex:none;text-align:right;font-family:var(--font-sans);font-size:10px;line-height:1.55;color:#e9c98e;letter-spacing:.03em;}',
    '.lbin-wait b{display:block;font-family:var(--font-serif);font-size:12px;font-weight:900;color:#ffe0a0;letter-spacing:.06em;}',
    '.lbin-empty{display:flex;align-items:center;gap:9px;padding:12px 14px;border-radius:13px;border:1px dashed rgba(127,227,224,.22);background:rgba(127,227,224,.035);font-family:var(--font-sans);font-size:11.5px;line-height:1.75;color:#99bfbe;letter-spacing:.025em;}',
    '.lbin-empty .lbin-ok{color:#8fe1b4;font-size:13px;flex:none;}',
    '.lbin-arrivals{display:flex;flex-wrap:wrap;gap:7px 8px;}',
    '.lbin-arrival{display:inline-flex;align-items:center;gap:6px;max-width:100%;padding:5px 10px;border-radius:999px;border:1px solid rgba(255,255,255,.095);background:rgba(255,255,255,.042);font-family:var(--font-sans);font-size:10.5px;line-height:1.5;color:#cfdfd5;letter-spacing:.02em;}',
    '.lbin-arrival.lbin-new{border-color:rgba(127,227,224,.45);background:rgba(127,227,224,.09);}',
    '.lbin-arrival b{font-family:var(--font-mono,Consolas,monospace);font-size:9px;color:#ffe1a1;letter-spacing:.03em;}',
    '.lbin-arrival .lbin-ateam{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:260px;}',
    '.lbin-arrival time{flex:none;font-family:var(--font-mono,Consolas,monospace);font-size:9px;color:#86a6a8;}',
    '.lbin-foot{display:flex;justify-content:space-between;gap:6px 15px;flex-wrap:wrap;margin-top:14px;padding-top:10px;border-top:1px solid rgba(242,200,121,.105);font-family:var(--font-sans);font-size:9.5px;line-height:1.65;color:#76989a;letter-spacing:.035em;}',
    '.lbin-foot .lbin-updated b{color:#a7cdc8;font-weight:700;}',
    '.lbin-fab{position:fixed;right:24px;bottom:86px;z-index:31;display:inline-flex;align-items:center;gap:7px;appearance:none;cursor:pointer;padding:9px 13px;border-radius:999px;border:1px solid rgba(127,227,224,.37);background:rgba(5,24,35,.88);backdrop-filter:blur(10px);color:#d9f4ee;font-family:var(--font-sans,"Microsoft YaHei",sans-serif);font-size:11px;font-weight:700;letter-spacing:.055em;box-shadow:0 12px 30px -12px rgba(0,0,0,.8);transition:transform .2s,border-color .2s,box-shadow .2s,opacity .2s;}',
    '.lbin-fab:hover{transform:translateY(-2px);border-color:rgba(127,227,224,.72);}',
    '.lbin-fab:focus-visible{outline:2px solid #7fe3e0;outline-offset:3px;}',
    '.lbin-fab .lbin-fcount{display:inline-flex;align-items:center;justify-content:center;min-width:18px;height:18px;padding:0 5px;border-radius:999px;background:linear-gradient(135deg,#ffe6a6,#efb85e);color:#102633;font-family:var(--font-mono,Consolas,monospace);font-size:9.5px;font-weight:900;letter-spacing:0;}',
    '.lbin-fab.lbin-ring{animation:lbinRing 1.1s ease-out 2;}',
    '@keyframes lbinRing{0%{box-shadow:0 0 0 0 rgba(127,227,224,.55),0 12px 30px -12px rgba(0,0,0,.8)}100%{box-shadow:0 0 0 13px rgba(127,227,224,0),0 12px 30px -12px rgba(0,0,0,.8)}}',
    '.lbin-offline .lbin-dot{background:#ffb08e;box-shadow:0 0 10px #ffb08e;animation:none;}',
    '@media(max-width:720px){.lbin-section{padding:32px 16px 0;}.lbin-fleet{padding:8px 10px;gap:8px;border-radius:13px;}.lbin-fleet-flag{width:32px;height:32px;border-radius:9px;}.lbin-fleet-flag svg{width:24px;height:24px;}.lbin-fleet strong{font-size:12px;}.lbin-fleet-tag{display:none;}.lbin-shell{border-radius:19px;padding:18px 14px 15px;}.lbin-top{gap:13px;}.lbin-stats{width:100%;min-width:0;padding:9px 2px;}.lbin-stat{padding:0 5px;}.lbin-title{font-size:25px;}.lbin-sub{font-size:11.5px;}.lbin-edition .lbin-ed-count{margin-left:0;flex-basis:100%;}.lbin-pcard{align-items:flex-start;flex-wrap:wrap;padding:10px 10px 10px 13px;gap:8px 9px;}.lbin-tag{margin-top:2px;}.lbin-pname{font-size:16px;}.lbin-wait{flex-basis:100%;text-align:left;padding-left:49px;display:flex;align-items:center;gap:6px;flex-wrap:wrap;}.lbin-wait b{display:inline;}.lbin-blockhead .lbin-countchip{margin-left:0;}.lbin-fab{right:14px;bottom:80px;padding:8px 11px;font-size:10px;}.lbin-arrival .lbin-ateam{max-width:180px;}}',
    '@media(prefers-reduced-motion:reduce){.lbin-dot,.lbin-pcard,.lbin-fab.lbin-ring{animation:none!important;}.lbin-fab,.lbin-shell{transition:none!important;}}'
  ].join('\n');
  var style = document.createElement('style'); style.id = 'logbookLiveStyle'; style.textContent = css; document.head.appendChild(style);

  var section = document.createElement('section');
  section.className = 'lbin-section'; section.id = 'liveInbox'; section.setAttribute('aria-labelledby', 'lbinTitle');
  section.innerHTML = '<div class="lbin-fleet" role="note" aria-label="赛事主题：千帆竞发"><span class="lbin-fleet-flag" aria-hidden="true"><svg viewBox="0 0 32 32" fill="none"><path d="M16.2 13V5" stroke="#f2c879" stroke-width="1.3" stroke-linecap="round"/><path d="M14.8 7.2L5.8 21.2h9V7.2z" fill="#f2c879" fill-opacity=".82"/><path d="M17.4 10.2l7.4 11h-7.4v-11z" fill="#7fe3e0" fill-opacity=".72"/><path d="M4.5 24.2c3-1.7 5.6-1.7 8.2 0 2.6 1.7 5.3 1.7 7.8 0 2.2-1.5 4.4-1.7 6.4-.7" stroke="#9eece2" stroke-width="1.15" stroke-linecap="round"/><path d="M8.4 28c2.3-1.2 4.5-1.2 6.7 0 2.2 1.1 4.5 1.1 6.7 0" stroke="#f2c879" stroke-opacity=".48" stroke-width=".9" stroke-linecap="round"/></svg></span><div class="lbin-fleet-copy"><small>HACKFLOWS S1 · 千帆竞发</small><strong>每一面帆都有自己的风，<em>每一支队伍都值得被看见。</em></strong></div><span class="lbin-fleet-tag">千帆竞发</span></div>' +
    '<div class="lbin-shell">' +
    '<div class="lbin-top"><div class="lbin-intro"><p class="lbin-eyebrow"><span class="lbin-dot"></span>LIVE INBOX · 实时稿箱<span class="lbin-sync">每 3 秒同步</span></p>' +
    '<h2 class="lbin-title" id="lbinTitle">新入港的船，先在这里亮个相。</h2>' +
    '<p class="lbin-sub">稿子已经收到，角色卡要等编辑部正式出刊才入册。这里先让每一支新队被看见——只同步回执信息，不公开未入刊原文。</p></div>' +
    '<div class="lbin-stats" role="group" aria-label="实时收稿概况"><div class="lbin-stat"><b data-lbin="teams">–</b><span>已报名队伍</span></div><div class="lbin-stat"><b data-lbin="submitted">–</b><span>已交稿队伍</span></div><div class="lbin-stat"><b data-lbin="subs">–</b><span>已收稿件</span></div></div></div>' +
    '<div class="lbin-edition"><span class="lbin-stamp">◈ 此刻在刊</span><b data-lbin="edition">—</b><em class="lbin-ed-theme" data-lbin="theme"></em><span class="lbin-ed-count" data-lbin="edcount"></span><span class="lbin-quality" data-lbin="quality" hidden></span></div>' +
    '<div class="lbin-blockhead"><h3>待入册的新面孔</h3><span class="lbin-blockhint">稿件已到，角色卡还在路上</span><span class="lbin-countchip" data-lbin="pendingCount">—</span></div><div class="lbin-pending" data-lbin="pending" aria-live="polite"></div>' +
    '<div class="lbin-blockhead"><h3>最新抵达的稿件</h3><span class="lbin-blockhint">只显示稿号、队伍与抵达时间</span></div><div class="lbin-arrivals" data-lbin="arrivals" aria-live="polite"></div>' +
    '<div class="lbin-foot"><span class="lbin-updated">同步状态：<b data-lbin="updated">正在连接收稿台…</b></span><span>收稿台实时公开数据 · 未入刊稿件不会在此公开原文</span></div></div>';
  var wall = document.getElementById('wall');
  if (wall && wall.parentNode === main) main.insertBefore(section, wall); else main.insertBefore(section, main.firstChild);
  function markTheme() {
    var strapline = document.getElementById('strapline');
    if (strapline && strapline.textContent.indexOf('千帆竞发') === -1) strapline.textContent = strapline.textContent.replace('HACKFLOWS S1', 'HACKFLOWS S1 · 千帆竞发');
  }
  // H5 的刊头由内联脚本填充；在它之后执行并在 load 兜底，确保主题字样不会被覆盖。
  document.addEventListener('DOMContentLoaded', markTheme);
  window.addEventListener('load', markTheme);
  markTheme();

  var fab = document.createElement('button'); fab.type = 'button'; fab.className = 'lbin-fab'; fab.setAttribute('aria-label', '查看实时稿箱');
  fab.innerHTML = '<span class="lbin-dot"></span><span data-lbin="fabtext">实时稿箱</span><span class="lbin-fcount" data-lbin="fabcount">·</span>';
  fab.addEventListener('click', function () { try { section.scrollIntoView({ behavior: 'smooth', block: 'start' }); } catch (e) { section.scrollIntoView(); } });
  document.body.appendChild(fab);
  // 稿箱模块真正滚到眼前时，收起悬浮入口，避免挡住实时内容；离开后再次出现，方便一键跳回。
  function updateFab() {
    var r = section.getBoundingClientRect(), h = window.innerHeight || document.documentElement.clientHeight || 0;
    var inView = r.top < h * 0.55 && r.bottom > 140;
    fab.style.opacity = inView ? '0' : '';
    fab.style.pointerEvents = inView ? 'none' : '';
    fab.tabIndex = inView ? -1 : 0;
  }
  window.addEventListener('scroll', updateFab, { passive: true });
  window.addEventListener('resize', updateFab);
  updateFab();
  function q(name) { return section.querySelector('[data-lbin="' + name + '"]'); }
  var knownSubs = null, knownPending = null, first = true, timer = null;
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function hm(iso) { var d = iso ? new Date(iso) : null; if (!d || isNaN(d.getTime())) return ''; return pad(d.getMonth() + 1) + '-' + pad(d.getDate()) + ' ' + pad(d.getHours()) + ':' + pad(d.getMinutes()); }
  function nowClock() { var d = new Date(); return pad(d.getHours()) + ':' + pad(d.getMinutes()) + ':' + pad(d.getSeconds()); }
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }

  function render(d) {
    var st = d.stats || {}, ed = d.edition || null, teams = d.teams || [], recent = d.recent || [];
    var pub = {}; if (ed && ed.cast) ed.cast.forEach(function (c) { if (c && c.team_id) pub[c.team_id] = true; });
    q('teams').textContent = st.teams == null ? 0 : st.teams; q('submitted').textContent = st.submitted_teams == null ? 0 : st.submitted_teams; q('subs').textContent = st.submissions == null ? 0 : st.submissions;
    if (ed) {
      var num = Number(ed.issue_no); q('edition').textContent = (isFinite(num) && num > 0 ? '第 ' + pad(num) + ' 期 · ' : '') + (ed.issue_label || ''); q('theme').textContent = ed.theme ? '「' + ed.theme + '」' : ''; q('edcount').textContent = '本期已入册 ' + (ed.card_count || 0) + ' 张角色卡';
    } else { q('edition').textContent = '样刊已发布'; q('theme').textContent = ''; q('edcount').textContent = ''; }
    var qbox = q('quality'); qbox.textContent = '';
    if (ed && ed.quality && Number(ed.quality.cards) > 0) {
      var aq = el('span', 'lbin-tick', '✓');
      qbox.appendChild(aq);
      qbox.appendChild(el('span', '', '出刊质检：' + Number(ed.quality.cards) + ' 张角色卡 · ' + Number(ed.quality.verified_quotes || 0) + ' 条高光引语逐字通过 · ' + Number(ed.quality.errors || 0) + ' 错误 / ' + Number(ed.quality.warnings || 0) + ' 提醒 · ' + (ed.quality.editorial_engine || '编辑部出刊')));
      qbox.hidden = false;
    } else { qbox.hidden = true; }
    var pending = teams.filter(function (t) { return Number(t.submission_count || 0) > 0 && !pub[t.team_id]; });
    var pc = q('pendingCount'); pc.textContent = pending.length ? ('待入册 ' + pending.length + ' 支') : (ed ? '全部已入册' : '等待编辑部入册');
    var box = q('pending'); box.innerHTML = '';
    if (pending.length) {
      pending.slice().sort(function (a, b) { return String(b.last_submission_at || '').localeCompare(String(a.last_submission_at || '')); }).forEach(function (t) {
        var card = el('div', 'lbin-pcard' + (!first && knownPending && !knownPending[t.team_id] ? ' isfresh' : ''));
        card.appendChild(el('span', 'lbin-tag', t.team_id));
        var pm = el('div', 'lbin-pmain'); pm.appendChild(el('strong', 'lbin-pname', t.team_name));
        var meta = el('div', 'lbin-pmeta'); meta.appendChild(el('span', 'lbin-numchip', '✦ 已收 ' + Number(t.submission_count || 0) + ' 稿')); var tm = hm(t.last_submission_at); if (tm) meta.appendChild(el('span', '', '最后一稿 ' + tm)); pm.appendChild(meta); card.appendChild(pm);
        var wait = el('div', 'lbin-wait'); wait.appendChild(el('b', '', '等待编辑部写下角色卡')); wait.appendChild(document.createTextNode('下一期见')); card.appendChild(wait); box.appendChild(card);
      });
    } else if (!teams.length) { var e0 = el('div', 'lbin-empty'); e0.appendChild(el('span', 'lbin-ok', '≈')); e0.appendChild(el('span', '', '稿箱还空着。第一支交稿的队伍，会在这里被第一眼看见。')); box.appendChild(e0); }
    else if (!Number(st.submitted_teams || 0)) { var e1 = el('div', 'lbin-empty'); e1.appendChild(el('span', 'lbin-ok', '≈')); e1.appendChild(el('span', '', '已经有 ' + Number(st.teams || 0) + ' 支队伍报名，还没有队伍交稿。第一声钟响后，新面孔会在这里出现。')); box.appendChild(e1); }
    else { var e2 = el('div', 'lbin-empty'); e2.appendChild(el('span', 'lbin-ok', '✦')); e2.appendChild(el('span', '', '此刻没有待入册的新队——已交稿的队伍都已经登刊。下一支新队来稿时，会自动亮在这里。')); box.appendChild(e2); }
    var arr = q('arrivals'); arr.innerHTML = '';
    if (!recent.length) { arr.appendChild(el('span', 'lbin-empty', '还没有来稿，等第一声钟响…')); }
    else { recent.slice(0, 4).forEach(function (s) { var isnew = !first && knownSubs && !knownSubs[s.submission_id]; var chip = el('span', 'lbin-arrival' + (isnew ? ' lbin-new' : '')); chip.appendChild(el('b', '', s.submission_id)); var team = el('span', 'lbin-ateam', s.team_id + ' · ' + s.team_name); team.title = s.team_id + ' · ' + s.team_name; chip.appendChild(team); var ts = hm(s.received_at); if (ts) chip.appendChild(el('time', '', ts)); arr.appendChild(chip); }); }
    q('updated').textContent = '已同步 ' + nowClock() + ' · 共 ' + Number(st.teams || 0) + ' 支队伍，' + pending.length + ' 支待入册';
    section.classList.remove('lbin-offline');
    var newSignal = !first && ((knownPending && pending.some(function (t) { return !knownPending[t.team_id]; })) || (knownSubs && recent.some(function (s) { return !knownSubs[s.submission_id]; })));
    if (newSignal) { section.classList.add('lbin-refresh'); fab.classList.add('lbin-ring'); clearTimeout(timer); timer = setTimeout(function () { section.classList.remove('lbin-refresh'); fab.classList.remove('lbin-ring'); }, 2600); }
    var fc = fab.querySelector('[data-lbin="fabcount"]'), ft = fab.querySelector('[data-lbin="fabtext"]');
    fc.textContent = pending.length ? String(pending.length) : '0'; ft.textContent = pending.length ? ('新入港 · 待入册') : (ed ? '实时稿箱 · 均已入册' : '实时稿箱'); fab.setAttribute('aria-label', '查看实时稿箱：' + (pending.length ? pending.length + ' 支待入册' : '当前没有待入册新队'));
    var np = {}, ns = {}; pending.forEach(function (t) { np[t.team_id] = true; }); recent.forEach(function (s) { ns[s.submission_id] = true; }); knownPending = np; knownSubs = ns; first = false;
  }

  function poll() {
    fetch('/api/state', { cache: 'no-store' }).then(function (r) { if (!r.ok) throw new Error('bad'); return r.json(); }).then(function (d) { if (!d || d.service !== 'logbook-desk') throw new Error('bad'); render(d); }).catch(function () { section.classList.add('lbin-offline'); q('updated').textContent = '暂时连不上收稿台，正在自动重试…'; });
  }
  poll(); setInterval(poll, 3000);
})();
