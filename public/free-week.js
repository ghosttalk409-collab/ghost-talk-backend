/* Free launch-week notice for the /app client.
 *
 * Kept in its own small file and loaded by boot.js, so the main app script never has to change
 * when the offer does. The server decides the truth: /api/launch returns promoEndsAt only while
 * this identity's free week is actually running, so the card disappears by itself when it is over
 * and never appears for someone who is paying.
 */
(function () {
  'use strict';

  var DAY = 24 * 60 * 60 * 1000;
  var DISMISS_KEY = 'ghost_launch_card_hidden_at';
  var card = null;
  var endsAt = 0;

  function read(k) {
    try { return localStorage.getItem(k) || ''; } catch (e) { return ''; }
  }

  function make(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text) n.textContent = text;
    return n;
  }

  function injectStyles() {
    if (document.getElementById('launch-card-css')) return;
    var css = make('style');
    css.id = 'launch-card-css';
    css.textContent = [
      '#launch-card{position:relative;background:linear-gradient(135deg,rgba(197,160,89,.22),rgba(197,160,89,.05));',
      'border:1px solid rgba(197,160,89,.55);border-radius:12px;padding:12px 14px 13px;margin-bottom:10px;}',
      '#launch-card .lc-top{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:6px;}',
      '#launch-card .lc-tag{font-size:10px;letter-spacing:1.6px;font-weight:700;color:#0b0d0c;',
      'background:linear-gradient(135deg,#e0bf78,#c5a059);border-radius:999px;padding:3px 9px;white-space:nowrap;}',
      '#launch-card .lc-close{background:transparent;border:0;color:#8892b0;font-size:16px;line-height:1;cursor:pointer;padding:0 2px;}',
      '#launch-card .lc-close:hover{color:#e2e8f0;}',
      '#launch-card .lc-title{display:block;font-family:Georgia,serif;font-size:14px;font-weight:400;color:#e8d7ad;margin-bottom:4px;}',
      '#launch-card .lc-sub{font-size:12px;color:#b9c0cd;line-height:1.5;margin:0 0 9px;}',
      '#launch-card .lc-btn{width:100%;background:transparent;border:1px solid rgba(197,160,89,.7);color:#e0bf78;',
      'border-radius:8px;padding:8px 10px;font-size:12px;font-weight:600;cursor:pointer;}',
      '#launch-card .lc-btn:hover{background:rgba(197,160,89,.16);}',
      '#launch-card .lc-fine{font-size:10.5px;color:#8892b0;margin:7px 0 0;text-align:center;}'
    ].join('');
    document.head.appendChild(css);
  }

  function place() {
    var target = document.getElementById('upgrade-card');
    if (target && target.parentNode) { target.parentNode.insertBefore(card, target); return true; }
    var panel = document.querySelector('.main-grid .panel');
    if (panel) { panel.insertBefore(card, panel.firstChild); return true; }
    var grid = document.querySelector('.main-grid') || document.body;
    grid.insertBefore(card, grid.firstChild);
    return true;
  }

  function build() {
    injectStyles();
    card = make('div', '');
    card.id = 'launch-card';

    var top = make('div', 'lc-top');
    top.appendChild(make('span', 'lc-tag', 'FREE LAUNCH WEEK'));
    var close = make('button', 'lc-close', '\u00d7');
    close.type = 'button';
    close.title = 'Hide this for now';
    close.onclick = function () {
      try { localStorage.setItem(DISMISS_KEY, String(Date.now())); } catch (e) {}
      remove();
    };
    top.appendChild(close);
    card.appendChild(top);

    card.appendChild(make('strong', 'lc-title', 'Every Premium feature is unlocked'));
    var sub = make('p', 'lc-sub', '');
    sub.id = 'launch-card-sub';
    card.appendChild(sub);

    var btn = make('button', 'lc-btn', 'See what happens after the week');
    btn.type = 'button';
    btn.onclick = function () {
      var badge = document.getElementById('tier-badge');
      if (badge) badge.click();               // the app already owns the plan sheet
    };
    card.appendChild(btn);
    card.appendChild(make('p', 'lc-fine', 'Nothing is charged automatically.'));
    place();
  }

  function remove() {
    if (card && card.parentNode) card.parentNode.removeChild(card);
    card = null;
  }

  function paint() {
    if (!card) return;
    var left = Math.max(0, Math.ceil((endsAt - Date.now()) / DAY));
    var sub = document.getElementById('launch-card-sub');
    if (!sub) return;
    var human = left > 1 ? left + ' days left' : (left === 1 ? 'Last day' : 'Ending today');
    sub.textContent = human + '. After that, Premium is optional: keep video calls, encrypted ' +
      'file sharing and your own handle with a monthly or yearly plan.';
  }

  function check() {
    var key = read('ghost_identity');
    var url = '/api/launch' + (key ? '?key=' + encodeURIComponent(key) : '');
    fetch(url, { cache: 'no-store' })
      .then(function (r) { return r.json(); })
      .then(function (d) {
        endsAt = Number(d && d.promoEndsAt) || 0;
        if (!endsAt || endsAt <= Date.now()) { remove(); return; }
        var hidden = Number(read(DISMISS_KEY)) || 0;
        if (hidden && Date.now() - hidden < 12 * 60 * 60 * 1000) return;   // a dismissal lasts a day
        if (!card) build();
        paint();
      })
      .catch(function () { /* offline or older server: show nothing rather than a wrong claim */ });
  }

  function start() {
    check();
    setInterval(paint, 60 * 1000);
    setInterval(check, 15 * 60 * 1000);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
