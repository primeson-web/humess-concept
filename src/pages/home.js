/* Головна: перемикання пакетів у hero, 3D-коробка, живий фон (canvas) */
(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const finePointer = matchMedia('(hover: hover) and (pointer: fine)').matches;
  // економний режим: «Заощадження трафіку», повільний інтернет або слабкий телефон —
  // фон не рухається і перемальовується лише під час зміни пакета
  const net = navigator.connection || {};
  const calm = reduce || net.saveData === true || /(^|-)2g$/.test(net.effectiveType || '') || (navigator.deviceMemory || 8) <= 2;
  let dirty = true;

  const STATES = {
    complex: {
      c: ['#3A70A9','#13A1C8','#19945F','#7FB13B','#E29915'],
      hl: 'linear-gradient(96deg,#3A70A9,#13A1C8 45%,#19945F)', href: 'complex.html',
      tag: 'COMPLEX', eyebrow: 'HUMESS Complex <i>· 361–365 показників</i>',
      title: 'Ваше здоров’я <em>в&nbsp;деталях</em>',
      short: 'Один зразок слини — харчування, вітаміни, спорт і спадкові схильності.',
      lead: 'Один зразок слини — і повна картина: харчування, вітаміни, фізична активність і спадкові схильності. Звіт ви обговорюєте з лікарем.',
      cta: 'Обрати Complex'
    },
    wellness: {
      c: ['#85C776','#4DB36B','#2AA872','#1E8F5E','#16714B'],
      hl: 'linear-gradient(96deg,#16714B,#2AA872)', href: 'wellness.html',
      tag: 'WELLNESS', eyebrow: 'HUMESS Wellness <i>· 238 показників</i>',
      title: 'Харчування і&nbsp;рух <em>під&nbsp;вашу&nbsp;ДНК</em>',
      short: 'Які вітаміни, раціон і навантаження підходять саме вам.',
      lead: 'Дізнайтеся, які вітаміни, раціон і навантаження підходять саме вам — персональні поради на основі ваших генів.',
      cta: 'Обрати Wellness'
    },
    disease: {
      c: ['#F2C94C','#E5AB10','#E39A16','#DE7B1C','#D46A12'],
      hl: 'linear-gradient(96deg,#C9650F,#DE7B1C 50%,#D9970C)', href: 'disease.html',
      tag: 'DISEASE', eyebrow: 'HUMESS Disease <i>· 124–128 показників</i>',
      title: 'Знати наперед, <em>діяти вчасно</em>',
      short: 'Спадкові схильності — і план профілактики разом із лікарем.',
      lead: 'Зрозумійте свої спадкові схильності заздалегідь і разом із лікарем HUMESS складіть план профілактики.',
      cta: 'Обрати Disease'
    }
  };
  const ORDER = ['complex','wellness','disease'];
  const AUTO_MS = 7000, FADE_MS = 1100, SPIN_MS = 900;

  const hex = h => [1,3,5].map(i => parseInt(h.slice(i,i+2),16));
  const rgb = c => `rgb(${c[0]|0},${c[1]|0},${c[2]|0})`;
  const ease = t => t<.5 ? 4*t*t*t : 1 - Math.pow(-2*t+2,3)/2;

  const root = document.documentElement;
  const hero = document.getElementById('hero');
  const stage = document.getElementById('stage');
  const box = document.getElementById('box');
  const cta = document.getElementById('heroCta');
  const swaps = [...hero.querySelectorAll('.swap')];
  const tabs = [...hero.querySelectorAll('.tab')];

  let current = 'complex', spinDir = 1;
  let cur = STATES.complex.c.map(hex), from = cur, to = cur, tStart = -1e9, spinStart = -1e9;
  let auto = !reduce, autoT = 0;

  function fill(k){
    const s = STATES[k];
    hero.querySelectorAll('[data-f]').forEach(el => { el.innerHTML = s[el.dataset.f]; });
    root.style.setProperty('--hl', s.hl);
    cta.href = s.href;
  }
  function setState(k, byUser, dir){
    if (byUser) auto = false;
    autoT = 0;
    if (k === current) return;
    spinDir = dir || (ORDER.indexOf(k) > ORDER.indexOf(current) ? 1 : -1);
    current = k;
    from = cur.map(x => x.slice());
    to = STATES[k].c.map(hex);
    const now = performance.now();
    tStart = now; spinStart = reduce ? -1e9 : now;
    tabs.forEach(t => t.setAttribute('aria-selected', t.dataset.k === k));
    swaps.forEach(s => s.classList.add('out'));
    setTimeout(() => { fill(k); swaps.forEach(s => s.classList.remove('out')); }, reduce ? 0 : 280);
  }
  const step = d => setState(ORDER[(ORDER.indexOf(current) + d + 3) % 3], true, d);

  tabs.forEach(t => t.addEventListener('click', () => setState(t.dataset.k, true)));
  document.getElementById('prev').addEventListener('click', () => step(-1));
  document.getElementById('next').addEventListener('click', () => step(1));

  // свайп по коробці
  let sx = null, sy = 0;
  stage.addEventListener('pointerdown', e => { if (e.target.closest('button')) return; sx = e.clientX; sy = e.clientY; });
  addEventListener('pointerup', e => {
    if (sx === null) return;
    const dx = e.clientX - sx, dy = e.clientY - sy; sx = null;
    if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy) * 1.3) step(dx < 0 ? 1 : -1);
  });
  addEventListener('pointercancel', () => { sx = null; });

  /* ---------- Canvas фон ---------- */
  const cv = document.getElementById('bg');
  const ctx = cv.getContext('2d');
  let W = 0, H = 0, dpr = 1, mob = true, sTop = .5, sBot = .8;
  function resize(){
    dirty = true;
    mob = innerWidth < 1000;
    dpr = Math.min(devicePixelRatio || 1, mob ? 1.5 : 2);
    W = hero.clientWidth; H = hero.clientHeight;
    cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
    const hr = hero.getBoundingClientRect(), sr = stage.getBoundingClientRect();
    sTop = (sr.top - hr.top) / H; sBot = (sr.bottom - hr.top) / H;
  }
  new ResizeObserver(resize).observe(hero);

  // курсор — лише на десктопі; на телефоні тап дає хвилю
  const mouse = {x: -9999, y: -9999, tx: -9999, ty: -9999, nx: 0, ny: 0, tnx: 0, tny: 0};
  if (finePointer){
    hero.addEventListener('pointermove', e => {
      const r = hero.getBoundingClientRect();
      mouse.tx = e.clientX - r.left; mouse.ty = e.clientY - r.top;
      mouse.tnx = (mouse.tx / r.width) * 2 - 1; mouse.tny = (mouse.ty / r.height) * 2 - 1;
      if (mouse.x < -999){ mouse.x = mouse.tx; mouse.y = mouse.ty; }
    });
    hero.addEventListener('pointerleave', () => { mouse.tx = mouse.ty = -9999; mouse.tnx = mouse.tny = 0; });
  }
  const ripples = [];
  hero.addEventListener('pointerdown', e => {
    if (e.target.closest('a,button')) return;
    const r = hero.getBoundingClientRect();
    ripples.push({x: e.clientX - r.left, y: e.clientY - r.top, t: performance.now()});
  });

  const parts = Array.from({length: 24}, () => ({x: Math.random(), y: Math.random(), r: .8 + Math.random() * 2.2, v: .000015 + Math.random() * .00004, a: .15 + Math.random() * .3}));

  function displace(x, y, now){
    let dx = 0, dy = 0;
    if (mouse.x > -999){
      const ex = x - mouse.x, ey = y - mouse.y, d = Math.hypot(ex, ey) || 1, R = 160;
      if (d < R){ const f = Math.pow(1 - d / R, 2) * 50; dx += ex / d * f; dy += ey / d * f; }
    }
    for (const rp of ripples){
      const age = now - rp.t; if (age > 1400) continue;
      const ex = x - rp.x, ey = y - rp.y, d = Math.hypot(ex, ey) || 1, rr = age * .6;
      const f = 22 * (1 - age / 1400) * Math.exp(-Math.pow((d - rr) / 45, 2));
      dx += ex / d * f; dy += ey / d * f;
    }
    return [x + dx, y + dy];
  }
  function dot(x, y, r, a){ ctx.globalAlpha = a; ctx.beginPath(); ctx.arc(x, y, r, 0, 6.2832); ctx.fill(); }
  function helix(o, now){
    ctx.lineCap = 'round';
    for (let i = 0; i < o.n; i++){
      const u = i / (o.n - 1);
      const x = o.x0 + (o.x1 - o.x0) * u, yc = o.y0 + (o.y1 - o.y0) * u;
      const t = o.phase + i * .38, s = Math.sin(t), dpt = Math.cos(t);
      const sway = calm ? 0 : Math.sin(now * .0008 + i * .5) * 3;
      const [ax, ay] = displace(x + sway, yc + o.A * s, now);
      const [bx, by] = displace(x - sway * .5, yc - o.A * s, now);
      const k = (dpt + 1) / 2;
      const fade = Math.min(1, Math.max(0, (x / W - o.fadeFrom) / .18));
      const al = o.alpha * fade;
      if (al <= 0.01) continue;
      ctx.globalAlpha = al * (.25 + .55 * k);
      ctx.strokeStyle = '#fff'; ctx.lineWidth = o.lw;
      ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(bx, by); ctx.stroke();
      ctx.fillStyle = '#fff';
      const front = dpt > 0;
      const [fx, fy] = front ? [ax, ay] : [bx, by];
      const [kx, ky] = front ? [bx, by] : [ax, ay];
      dot(fx, fy, (2 + 3.4 * Math.abs(dpt)) * o.s, al * (.55 + .45 * Math.abs(dpt)));
      dot(kx, ky, 1.5 * o.s, al * .4);
    }
    ctx.globalAlpha = 1;
  }

  let visible = true;
  new IntersectionObserver(([en]) => { visible = en.isIntersecting; }).observe(hero);

  let last = performance.now(), lastDraw = 0;
  function frame(now){
    requestAnimationFrame(frame);
    const dt = Math.min(64, now - last); last = now;

    const k = ease(Math.min(1, (now - tStart) / (reduce ? 1 : FADE_MS)));
    cur = from.map((c, i) => c.map((v, j) => v + (to[i][j] - v) * k));
    ['--a','--b','--c','--d','--e'].forEach((v,i) => root.style.setProperty(v, rgb(cur[i])));

    // автозміна пакетів кожні 7 с (без індикатора); стоп після дії користувача або коли відкрите меню
    if (auto && visible && !document.body.classList.contains('menu-open')){
      autoT += dt;
      if (autoT >= AUTO_MS) setState(ORDER[(ORDER.indexOf(current) + 1) % 3], false, 1);
    }

    const sm = Math.min(1, (1 - Math.pow(.001, dt / 1000)) * 6);
    if (mouse.tx > -999){ mouse.x += (mouse.tx - mouse.x) * sm; mouse.y += (mouse.ty - mouse.y) * sm; } else { mouse.x = mouse.y = -9999; }
    mouse.nx += (mouse.tnx - mouse.nx) * sm * .5;
    mouse.ny += (mouse.tny - mouse.ny) * sm * .5;

    if (visible){
      const sp = Math.min(1, (now - spinStart) / SPIN_MS);
      const spin = sp < 1 ? 360 * ease(sp) * spinDir : 0;
      const fl = calm ? 0 : Math.sin(now / 1500) * 6;
      const idle = (calm || finePointer) ? 0 : Math.sin(now / 2600) * 9;
      box.style.transform = `translateY(${fl}px) rotateX(${-9 - mouse.ny * 8}deg) rotateY(${-24 + idle + mouse.nx * 14 + spin}deg)`;
    }

    while (ripples.length && now - ripples[0].t > 1400){ ripples.shift(); dirty = true; }

    // телефон: фон ~30 кадрів/с — економія батареї
    if (!visible || !W || (mob && now - lastDraw < 32)) return;
    if (calm && k >= 1 && !ripples.length && !dirty) return;
    dirty = false; lastDraw = now;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const g = mob ? ctx.createLinearGradient(0, H * sTop, W, H * sBot) : ctx.createLinearGradient(0, H * .2, W, H * .8);
    [0, .3, .55, .76, 1].forEach((p, i) => g.addColorStop(p, rgb(cur[i])));
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);

    // «світліше біля тексту, насиченіше біля коробки»
    let l;
    if (mob){
      l = ctx.createLinearGradient(0, 0, 0, H);
      const a = Math.max(.05, sTop), b = Math.min(.98, sBot);
      l.addColorStop(0, 'rgba(255,255,255,.96)');
      l.addColorStop(a, 'rgba(255,255,255,.88)');
      l.addColorStop(a + .1, 'rgba(255,255,255,.04)');
      l.addColorStop(b - .12, 'rgba(255,255,255,0)');
      l.addColorStop(b - .01, 'rgba(255,255,255,.86)');
      l.addColorStop(1, 'rgba(255,255,255,.94)');
    } else {
      l = ctx.createLinearGradient(0, 0, W, 0);
      l.addColorStop(0, 'rgba(255,255,255,.95)'); l.addColorStop(.3, 'rgba(255,255,255,.86)'); l.addColorStop(.5, 'rgba(255,255,255,.35)'); l.addColorStop(.68, 'rgba(255,255,255,0)');
    }
    ctx.fillStyle = l; ctx.fillRect(0, 0, W, H);

    if (mouse.x > -999){
      const r = ctx.createRadialGradient(mouse.x, mouse.y, 0, mouse.x, mouse.y, Math.max(W, H) * .3);
      r.addColorStop(0, 'rgba(255,255,255,.18)'); r.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.fillStyle = r; ctx.fillRect(0, 0, W, H);
    }

    ctx.fillStyle = '#fff';
    for (const p of parts){
      if (!calm){ p.y -= p.v * dt * (mob ? 2 : 1); if (p.y < -.02){ p.y = 1.02; p.x = Math.random(); } }
      const vis = mob ? (p.y > sTop && p.y < sBot ? 1 : 0) : (p.x > .45 ? 1 : 0);
      if (vis) dot(p.x * W + (calm ? 0 : Math.sin(now * .0006 + p.r * 9) * 8), p.y * H, p.r, p.a);
    }
    ctx.globalAlpha = 1;

    const ph = calm ? 0 : now;
    if (mob){
      const yc = H * (sTop + sBot) / 2;
      helix({x0: -W * .1, y0: yc + H * .06, x1: W * 1.1, y1: yc - H * .07, n: 22, A: H * .045, phase: ph * .00035, alpha: .85, lw: 1.4, s: .75, fadeFrom: -1}, now);
    } else {
      helix({x0: W * .4, y0: H * .9, x1: W * 1.05, y1: H * .5, n: 44, A: H * .13, phase: ph * .00045, alpha: 1, lw: 1.6, s: 1, fadeFrom: .42}, now);
      helix({x0: W * .5, y0: H * .22, x1: W * 1.1, y1: H * .04, n: 28, A: H * .08, phase: -ph * .0003 + 2, alpha: .4, lw: 1.1, s: .8, fadeFrom: .5}, now);
    }
  }

  fill('complex'); resize();
  window.HUMESS && window.HUMESS.drawStrands();
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(resize);
  requestAnimationFrame(frame);
})();
