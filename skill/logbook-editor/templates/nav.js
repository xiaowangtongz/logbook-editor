/* 航海日志 v1.6 · 统一工作台目录（Shadow DOM，隔离宿主页面样式；不依赖任何外部资源） */
(function () {
  'use strict';
  if (window.__logbookNavMounted) return;
  window.__logbookNavMounted = true;

  var here = location.pathname.replace(/\/+$/, '') || '/';
  if (here === '/index.html') here = '/';
  var localHost = ['127.0.0.1', 'localhost', '::1', '[::1]'].indexOf(location.hostname) !== -1;
  var adminView = localHost || window.__LOGBOOK_ADMIN__ === true;
  var organizerItems = [
    { href: '/hub', title: '工作台总览', desc: '所有入口 · 现场实时概况', tag: '目录' },
    { href: '/desk', title: '收稿值班台', desc: '进度 · 催稿 · 稿件 · 撤回 · 导出' },
    { href: '/show', title: '投屏展示', desc: '大屏二维码 · 实时数据 · 人气灯塔榜' },
    { href: '/cheer', title: '应援墙', desc: '为喜欢的队伍点一盏灯' },
    { href: '/submit', title: '手机投稿页', desc: '输入队名 · 现场自动归队或报名' },
    { href: '/', title: '今日样刊', desc: '角色卡图鉴 · 大屏巡游 · 再投一稿' },
    { href: '/archive', title: '航海档案室', desc: '三期时间线 · 往期原件 · 跨期角色名册', tag: '新' }
  ];
  var guestItems = [
    { href: '/submit', title: '写今日队志', desc: '输入队名，写下今天真实做了什么' },
    { href: '/cheer', title: '点亮灯塔', desc: '为喜欢的队伍应援，一人一队一盏' },
    { href: '/', title: '看今日样刊', desc: '看看各队变成了哪片海' },
    { href: '/archive', title: '航海档案室', desc: '翻往期样刊 · 找陪你出航的化身', tag: '新' }
  ];
  var items = adminView ? organizerItems : guestItems;
  var archiveView = here === '/archive' || here.indexOf('/archive/') === 0;
  var pageName = { '/hub': '工作台总览', '/desk': '收稿值班台', '/show': '投屏展示', '/cheer': '应援墙', '/submit': '手机投稿页', '/': '今日样刊', '/archive': '航海档案室' }[here] || (archiveView ? '航海档案室 · 往期回看' : '');
  var projector = here === '/show';

  function icon(name) {
    var paths = {
      menu: '<path d="M4 7h16M4 12h16M4 17h10"/>',
      close: '<path d="M6 6l12 12M18 6L6 18"/>',
      compass: '<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>',
      arrow: '<path d="M5 12h14M13 6l6 6-6 6"/>',
      spark: '<path d="M12 2l2.2 7.8L22 12l-7.8 2.2L12 22l-2.2-7.8L2 12l7.8-2.2z"/>'
    };
    return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + paths[name] + '</svg>';
  }

  var host = document.createElement('div');
  host.id = 'logbook-nav-root';
  host.setAttribute('data-logbook-nav', adminView ? 'organizer' : 'guest');
  var shadow = host.attachShadow({ mode: 'open' });
  var navHtml = items.map(function (it, idx) {
    var active = here === it.href || (it.href === '/archive' && archiveView);
    return '<a class="lb-item' + (active ? ' active' : '') + '" href="' + it.href + '"' + (active ? ' aria-current="page"' : '') + '>' +
      '<span class="lb-num">' + ('0' + (idx + 1)).slice(-2) + '</span>' +
      '<span class="lb-copy"><span class="lb-title">' + it.title + '</span><span class="lb-desc">' + it.desc + '</span></span>' +
      (it.tag ? '<span class="lb-tag">' + it.tag + '</span>' : '<span class="lb-go">' + icon('arrow') + '</span>') + '</a>';
  }).join('');

  shadow.innerHTML = '<style>' +
    ':host{all:initial;font-family:"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",system-ui,sans-serif;color:#f5edd9}' +
    '*,*::before,*::after{box-sizing:border-box}' +
    '.lb-btn{position:fixed;left:22px;bottom:22px;z-index:2147483000;display:inline-flex;align-items:center;gap:8px;appearance:none;cursor:pointer;padding:10px 16px 10px 13px;border-radius:999px;border:1px solid rgba(255,235,183,.85);background:linear-gradient(140deg,#ffe8b0,#eebd63);color:#102633;font:900 13px/1 "PingFang SC","Microsoft YaHei",system-ui,sans-serif;letter-spacing:.08em;box-shadow:0 12px 30px -8px rgba(0,0,0,.7),0 0 26px -8px rgba(255,207,112,.55);transition:transform .18s,filter .18s,opacity .22s;opacity:.96}' +
    '.lb-btn:hover{transform:translateY(-2px);filter:brightness(1.06);opacity:1}' +
    '.lb-btn:focus-visible{outline:2px solid #7fe3e0;outline-offset:3px}' +
    '.lb-btn svg{width:17px;height:17px}' +
    '.lb-btn.subtle{background:rgba(6,25,37,.78);color:#ffe2a3;border-color:rgba(242,200,121,.36);box-shadow:none;backdrop-filter:blur(8px);opacity:.24;padding:8px 13px 8px 10px;font-size:11px}' +
    '.lb-btn.subtle:hover,.lb-btn.subtle:focus-visible{opacity:1}' +
    '.lb-scrim{position:fixed;inset:0;z-index:2147483010;background:rgba(2,10,17,.64);backdrop-filter:blur(4px);opacity:0;visibility:hidden;transition:opacity .24s,visibility .24s}' +
    '.lb-drawer{position:fixed;left:0;top:0;bottom:0;z-index:2147483020;width:min(326px,88vw);display:flex;flex-direction:column;background:radial-gradient(ellipse 120% 38% at 0% 0%,#1a6075 0%,rgba(18,73,94,.45) 44%,transparent 78%),linear-gradient(165deg,#092130 0%,#071925 52%,#04131e 100%);border-right:1px solid rgba(242,200,121,.23);box-shadow:26px 0 70px -22px rgba(0,0,0,.86);transform:translateX(-104%);transition:transform .3s cubic-bezier(.2,.8,.2,1);overflow:hidden}' +
    '.lb-drawer::before{content:"";position:absolute;right:-80px;top:85px;width:200px;height:200px;border-radius:50%;background:radial-gradient(circle,rgba(127,227,224,.13),transparent 68%);pointer-events:none}' +
    ':host(.open) .lb-scrim{opacity:1;visibility:visible}:host(.open) .lb-drawer{transform:translateX(0)}' +
    '.lb-head{position:relative;display:flex;align-items:flex-start;justify-content:space-between;gap:12px;padding:25px 20px 19px 22px;border-bottom:1px solid rgba(242,200,121,.16)}' +
    '.lb-kicker{display:flex;align-items:center;gap:6px;font:700 9px/1.4 "Cascadia Mono",Consolas,monospace;letter-spacing:.2em;color:#f1cd86;white-space:nowrap}.lb-kicker svg{width:11px;height:11px;color:#ffd36e}' +
    '.lb-brand{margin-top:7px;font-family:"Noto Serif SC","Source Han Serif SC","Songti SC","STZhongsong","SimSun",serif;font-weight:900;font-size:27px;line-height:1.15;letter-spacing:.12em;color:#fff0cf}' +
    '.lb-sub{margin-top:7px;font-size:11px;letter-spacing:.055em;color:#95b4b5}' +
    '.lb-close{flex:none;width:34px;height:34px;border-radius:50%;border:1px solid rgba(255,255,255,.14);background:rgba(255,255,255,.055);color:#e9d9b5;display:grid;place-items:center;cursor:pointer;transition:background .18s}' +
    '.lb-close:hover{background:rgba(255,255,255,.13)}.lb-close:focus-visible{outline:2px solid #7fe3e0;outline-offset:2px}.lb-close svg{width:16px;height:16px}' +
    '.lb-label{display:flex;align-items:center;gap:9px;margin:17px 22px 8px;font:700 9.5px/1.4 "Cascadia Mono",Consolas,monospace;letter-spacing:.17em;color:#7fa4a7}' +
    '.lb-label::after{content:"";flex:1;height:1px;background:linear-gradient(90deg,rgba(242,200,121,.23),transparent)}' +
    '.lb-list{position:relative;padding:0 11px;display:flex;flex-direction:column;gap:2px;overflow-y:auto;min-height:0}' +
    '.lb-item{display:flex;align-items:center;gap:10px;padding:6px 10px 6px 11px;border-radius:13px;border:1px solid transparent;text-decoration:none;color:#e7e4d4;transition:background .18s,border-color .18s,transform .18s}' +
    '.lb-item:hover{background:rgba(255,255,255,.065);border-color:rgba(255,255,255,.075);transform:translateX(2px)}' +
    '.lb-item:focus-visible{outline:2px solid #7fe3e0;outline-offset:1px}' +
    '.lb-item.active{background:linear-gradient(110deg,rgba(242,200,121,.15),rgba(242,200,121,.04));border-color:rgba(242,200,121,.32)}' +
    '.lb-num{flex:none;width:27px;font:800 10px/1 "Cascadia Mono",Consolas,monospace;letter-spacing:.04em;color:#c8a76a}.lb-item.active .lb-num{color:#ffe3a5}' +
    '.lb-copy{flex:1;min-width:0;display:flex;flex-direction:column;gap:3px}.lb-title{font-family:"Noto Serif SC","Source Han Serif SC","Songti SC","STZhongsong","SimSun",serif;font-size:15px;font-weight:900;letter-spacing:.06em;color:#f7edd4;line-height:1.25}.lb-item.active .lb-title{color:#ffe6a8}' +
    '.lb-desc{font-size:10px;line-height:1.45;letter-spacing:.025em;color:#8ca9ac;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}' +
    '.lb-tag{flex:none;font-size:8.5px;padding:2px 6px;border-radius:999px;border:1px solid rgba(127,227,224,.3);color:#91dbd8;background:rgba(127,227,224,.075);letter-spacing:.06em}' +
    '.lb-go{flex:none;width:15px;height:15px;color:#648489;display:grid;place-items:center}.lb-go svg{width:13px;height:13px}.lb-item:hover .lb-go,.lb-item.active .lb-go{color:#ffdd97}' +
    '.lb-foot{position:relative;margin-top:auto;padding:12px 22px 17px;border-top:1px solid rgba(242,200,121,.13);font-size:9.5px;line-height:1.8;color:#77979a;letter-spacing:.035em}' +
    '.lb-foot b{display:block;margin-bottom:2px;color:#d3bd8e;font-weight:700;letter-spacing:.08em}.lb-foot code{font-family:"Cascadia Mono",Consolas,monospace;font-size:9px;color:#9fc6c4}' +
    '@media(max-height:680px){.lb-head{padding-top:16px;padding-bottom:11px}.lb-brand{font-size:23px}.lb-label{margin-top:10px;margin-bottom:6px}.lb-item{padding-top:5px;padding-bottom:5px}.lb-foot{padding-top:9px;padding-bottom:13px}}' +
    '@media(max-width:600px){.lb-btn{left:14px;bottom:calc(15px + env(safe-area-inset-bottom));padding:9px 14px 9px 11px;font-size:12px}}' +
    '@media(prefers-reduced-motion:reduce){*{transition:none!important}}' +
    '</style>' +
    '<button class="lb-btn' + (projector ? ' subtle' : '') + '" type="button" aria-label="打开目录" aria-expanded="false" title="打开航海日志目录（Alt+H）">' + icon('menu') + '<span>' + (adminView ? '目录' : '入口') + '</span></button>' +
    '<div class="lb-scrim"></div>' +
    '<aside class="lb-drawer" role="dialog" aria-modal="true" aria-label="航海日志目录" aria-hidden="true">' +
      '<div class="lb-head"><div><span class="lb-kicker">' + icon('spark') + 'LOGBOOK · ' + (adminView ? 'STUDIO' : 'LIVE') + '</span><div class="lb-brand">航海日志</div><div class="lb-sub">' + (adminView ? '主编的工作台' : '现场入口 · 找到你想去的地方') + '</div></div><button class="lb-close" type="button" aria-label="关闭目录">' + icon('close') + '</button></div>' +
      '<div class="lb-label">' + (adminView ? '管理目录 · ' + (pageName || '现场工作台') : '现场目录 · SAME WI-FI') + '</div>' +
      '<nav class="lb-list" aria-label="页面目录">' + navHtml + '</nav>' +
      '<div class="lb-foot"><b>' + (adminView ? '管理员视图已启用' : '千帆竞发 · 你已经在现场啦') + '</b>' + (adminView ? '当前页面：' + (pageName || '现场页面') + '　·　按 Esc 关闭<br>管理员登录后才显示完整工作台；访客只看到投稿／应援／样刊入口。' : '每一艘认真出航的船都值得被看见。<br>写稿、点灯、看角色卡都在这里；投稿与应援数据会实时出现在大屏。') + '</div>' +
    '</aside>';

  var ui = { btn: shadow.querySelector('.lb-btn'), close: shadow.querySelector('.lb-close'), scrim: shadow.querySelector('.lb-scrim'), drawer: shadow.querySelector('.lb-drawer') };
  var lastFocus = null;
  function setOpen(open) {
    host.classList.toggle('open', open);
    ui.btn.setAttribute('aria-expanded', String(open));
    ui.drawer.setAttribute('aria-hidden', String(!open));
    if (open) { lastFocus = (document.activeElement && document.activeElement !== host) ? document.activeElement : ui.btn; ui.close.focus(); }
    else if (lastFocus && lastFocus.focus) { try { lastFocus.focus({ preventScroll: true }); } catch (e) { lastFocus.focus(); } }
  }
  ui.btn.addEventListener('click', function () { setOpen(!host.classList.contains('open')); });
  ui.close.addEventListener('click', function () { setOpen(false); });
  ui.scrim.addEventListener('click', function () { setOpen(false); });
  document.addEventListener('keydown', function (ev) {
    if (ev.key === 'Escape' && host.classList.contains('open')) { ev.preventDefault(); setOpen(false); }
    if (ev.altKey && !ev.ctrlKey && !ev.metaKey && String(ev.key).toLowerCase() === 'h') { ev.preventDefault(); setOpen(!host.classList.contains('open')); }
    if (ev.key === 'Tab' && host.classList.contains('open')) {
      var focusables = Array.from(shadow.querySelectorAll('a[href],button')).filter(function (el) { return el.offsetParent !== null || el === ui.btn; });
      var visible = Array.from(shadow.querySelectorAll('.lb-drawer a[href],.lb-drawer button')).filter(function (el) { return el.offsetParent !== null; });
      if (!visible.length) return;
      var first = visible[0], last = visible[visible.length - 1];
      if (ev.shiftKey && shadow.activeElement === first) { ev.preventDefault(); last.focus(); }
      else if (!ev.shiftKey && shadow.activeElement === last) { ev.preventDefault(); first.focus(); }
    }
  });
  // 页面内跳转后（bfcache 恢复）确保抽屉是关的
  window.addEventListener('pageshow', function () { host.classList.remove('open'); ui.btn.setAttribute('aria-expanded', 'false'); ui.drawer.setAttribute('aria-hidden', 'true'); });
  document.body.appendChild(host);
})();
