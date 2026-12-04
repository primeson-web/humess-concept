/* HUMESS — спільна поведінка сайту: меню, форма, липка панель, каруселі, нитки ДНК. */
(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- Мобільне меню ---------- */
  const menu = document.getElementById('menu');
  const openBtn = document.getElementById('menuOpen');
  function setMenu(open){
    if (!menu) return;
    menu.classList.toggle('open', open);
    menu.setAttribute('aria-hidden', !open);
    openBtn && openBtn.setAttribute('aria-expanded', open);
    document.body.classList.toggle('menu-open', open);
    if (open) setTimeout(() => document.getElementById('menuClose').focus(), 50);
    else openBtn && openBtn.focus({preventScroll: true});
  }
  if (menu && openBtn){
    openBtn.addEventListener('click', () => setMenu(true));
    document.getElementById('menuClose').addEventListener('click', () => setMenu(false));
    addEventListener('keydown', e => { if (e.key === 'Escape' && menu.classList.contains('open')) setMenu(false); });
    menu.querySelectorAll('a').forEach(a => a.addEventListener('click', () => setMenu(false)));
    addEventListener('resize', () => { if (innerWidth >= 1000 && menu.classList.contains('open')) setMenu(false); });
  }

  /* ---------- Форми заявки (прототип: дані нікуди не надсилаються) ---------- */
  document.querySelectorAll('form.form').forEach(form => {
    form.addEventListener('submit', e => {
      e.preventDefault();
      const bad = [...form.querySelectorAll('input[required]')].find(i => !i.value.trim());
      if (bad){ bad.classList.add('is-error'); bad.focus(); return; }
      form.classList.add('sent');
    });
    form.querySelectorAll('input').forEach(i => i.addEventListener('input', () => i.classList.remove('is-error')));
  });

  /* ---------- Липка панель: після [data-dock-after], ховається біля форми ---------- */
  const dock = document.getElementById('dock');
  const after = document.querySelector('[data-dock-after]');
  const consult = document.getElementById('consult');
  if (dock && after){
    document.body.classList.add('has-dock');
    let on = false, queued = false;
    const check = () => {
      queued = false;
      const cr = consult ? consult.getBoundingClientRect() : null;
      const next = after.getBoundingClientRect().bottom < 0 && !(cr && cr.top < innerHeight && cr.bottom > 0);
      if (next === on) return;
      on = next;
      dock.classList.toggle('on', on);
      dock.setAttribute('aria-hidden', !on);
      dock.querySelectorAll('a,button').forEach(a => a.tabIndex = on ? 0 : -1);
    };
    addEventListener('scroll', () => { if (!queued){ queued = true; requestAnimationFrame(check); } }, {passive: true});
    check();
  }

  /* ---------- Пагінатор для .rail + .pager ---------- */
  document.querySelectorAll('.rail').forEach(rail => {
    const pager = rail.nextElementSibling;
    if (!pager || !pager.classList.contains('pager')) return;
    pager.innerHTML = [...rail.children].map((_, i) => `<i${i ? '' : ' class="on"'}></i>`).join('');
    const dots = [...pager.children];
    rail.addEventListener('scroll', () => {
      const items = [...rail.children];
      let best = 0, bd = 1e9;
      items.forEach((it, i) => { const d = Math.abs(it.offsetLeft - items[0].offsetLeft - rail.scrollLeft); if (d < bd){ bd = d; best = i; } });
      if (rail.scrollLeft + rail.clientWidth >= rail.scrollWidth - 4) best = items.length - 1;
      dots.forEach((d, i) => d.classList.toggle('on', i === best));
    }, {passive: true});
  });

  /* ---------- Нитки ДНК з упаковки (SVG у реальних пікселях) ---------- */
  function strandsSVG(svg, seed){
    const r = svg.getBoundingClientRect();
    if (r.width < 2) return;
    const W = Math.round(r.width), H = Math.max(40, Math.round(r.height));
    svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
    const n = Math.max(10, Math.round(W / 13)); let out = '';
    for (let i = 0; i < n; i++){
      const x = 10 + i * (W - 20) / (n - 1);
      const base = H - 4 - (i / n) * H * .18;
      const len = H * (.22 + .5 * Math.abs(Math.sin(i * .42 + seed)));
      const top = base - len, tilt = Math.sin(i * .3 + seed) * 6, big = i % 7 === 3;
      out += `<line x1="${x}" y1="${base}" x2="${x+tilt}" y2="${top}" stroke="rgba(255,255,255,.75)" stroke-width="1.5"/>`;
      out += `<circle cx="${x+tilt}" cy="${top}" r="${big ? 4.5 : 2.6}" fill="#fff" opacity="${big ? 1 : .85}"/>`;
    }
    svg.innerHTML = out;
  }
  const drawStrands = () => document.querySelectorAll('svg.strands').forEach((s, i) => strandsSVG(s, i * .9));
  let rsT, lastW = innerWidth;
  addEventListener('resize', () => { if (innerWidth === lastW) return; lastW = innerWidth; clearTimeout(rsT); rsT = setTimeout(drawStrands, 150); });
  drawStrands();
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(drawStrands);

  /* ---------- Копіювання (сторінка дизайн-системи) ---------- */
  document.querySelectorAll('button[data-copy],button[data-value]').forEach(b => b.addEventListener('click', async () => {
    const src = b.dataset.copy ? document.querySelector(b.dataset.copy) : null;
    const text = b.dataset.value || (src ? src.textContent : '');
    try { await navigator.clipboard.writeText(text); const t = b.textContent; b.textContent = 'Скопійовано'; setTimeout(() => b.textContent = t, 1400); } catch(e){}
  }));

  /* ---------- Скопіювати посилання на сторінку ---------- */
  document.querySelectorAll('[data-copy-url]').forEach(b => b.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(location.href.split('#')[0]); const t = b.textContent; b.textContent = 'Скопійовано'; setTimeout(() => b.textContent = t, 1400); } catch(e){}
  }));

  /* ---------- Офлайн-кеш: сторінки відкриваються й без інтернету (sw.js) ---------- */
  if ('serviceWorker' in navigator && location.protocol === 'https:'){
    addEventListener('load', () => navigator.serviceWorker.register('sw.js').catch(() => {}));
  }

  window.HUMESS = {drawStrands, setMenu, reduce};
})();
