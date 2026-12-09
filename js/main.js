// Small progressive enhancements — the site works without JS.
(() => {
  const nav = document.querySelector('.nav');
  const toggle = document.querySelector('.nav__toggle');
  const bar = document.querySelector('.top-bar');

  // Scroll progress bar + nav shadow
  const onScroll = () => {
    const max = document.documentElement.scrollHeight - innerHeight;
    if (bar) bar.style.setProperty('--progress', max > 0 ? (scrollY / max).toFixed(4) : 0);
    if (nav) nav.classList.toggle('is-scrolled', scrollY > 40);
  };
  addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  // Mobile menu
  if (toggle && nav) {
    toggle.addEventListener('click', () => {
      const open = nav.classList.toggle('is-open');
      toggle.setAttribute('aria-expanded', String(open));
    });
    nav.querySelectorAll('.nav__links a').forEach((a) =>
      a.addEventListener('click', () => {
        nav.classList.remove('is-open');
        toggle.setAttribute('aria-expanded', 'false');
      })
    );
  }

  // Reveal on scroll
  const items = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(
      (entries) => entries.forEach((e) => {
        if (e.isIntersecting) { e.target.classList.add('is-visible'); io.unobserve(e.target); }
      }),
      { rootMargin: '0px 0px -8% 0px', threshold: 0.08 }
    );
    items.forEach((el, i) => {
      // light stagger for siblings
      el.style.transitionDelay = `${Math.min(i % 4, 3) * 70}ms`;
      io.observe(el);
    });
  } else {
    items.forEach((el) => el.classList.add('is-visible'));
  }

  // Landing page: grid cells light up under the cursor anywhere on the page and
  // fade out, leaving a short trail. Cells live in page coordinates so they line
  // up with the hero grid (which starts at the top of the page) while scrolling.
  const trail = document.querySelector('.page-trail');
  if (trail && matchMedia('(hover: hover) and (pointer: fine)').matches &&
      !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const CELL = 25;          // must match the CSS grid size on .hero::before
    const FADE = 1100;        // ms for a lit cell to fade out
    const ctx = trail.getContext('2d');
    const cells = new Map();  // "col,row" -> intensity 0..1
    let last = null, raf = 0, prev = 0, dpr = 1;

    const resize = () => {
      dpr = Math.min(devicePixelRatio || 1, 2);
      trail.width = innerWidth * dpr;
      trail.height = innerHeight * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    };
    addEventListener('resize', resize);
    resize();

    const light = (c, r, v) => {
      const k = c + ',' + r;
      if ((cells.get(k) || 0) < v) cells.set(k, v);
    };
    const hit = (x, y) => {
      const c = Math.floor(x / CELL), r = Math.floor(y / CELL);
      light(c, r, 1);
      light(c - 1, r, 0.45); light(c + 1, r, 0.45);
      light(c, r - 1, 0.45); light(c, r + 1, 0.45);
    };

    const draw = (t) => {
      const dt = prev ? t - prev : 16;
      prev = t;
      ctx.clearRect(0, 0, innerWidth, innerHeight);
      ctx.shadowColor = 'rgba(70, 110, 255, 0.45)';
      ctx.shadowBlur = 3;
      const sx = scrollX, sy = scrollY;
      for (const [k, v] of cells) {
        const a = v - dt / FADE;
        if (a <= 0) { cells.delete(k); continue; }
        cells.set(k, a);
        const [c, r] = k.split(',').map(Number);
        const x = c * CELL - sx + 0.5, y = r * CELL - sy + 0.5;
        ctx.fillStyle = `rgba(60, 90, 255, ${a * 0.05})`;
        ctx.fillRect(x, y, CELL, CELL);
        ctx.strokeStyle = `rgba(90, 130, 255, ${a * 0.55})`;
        ctx.lineWidth = 1;
        ctx.strokeRect(x, y, CELL, CELL);
      }
      raf = cells.size ? requestAnimationFrame(draw) : 0;
      if (!raf) prev = 0;
    };

    document.addEventListener('pointermove', (e) => {
      if (e.pointerType && e.pointerType !== 'mouse') return;
      const x = e.pageX, y = e.pageY;
      // fill in cells between samples so fast moves leave a continuous trail
      if (last) {
        const steps = Math.ceil(Math.hypot(x - last.x, y - last.y) / (CELL / 2));
        for (let i = 1; i < steps; i++) hit(last.x + ((x - last.x) * i) / steps, last.y + ((y - last.y) * i) / steps);
      }
      hit(x, y);
      last = { x, y };
      if (!raf) raf = requestAnimationFrame(draw);
    });
    document.documentElement.addEventListener('pointerleave', () => { last = null; });
    // keep lit cells pinned to the page while it scrolls
    addEventListener('scroll', () => { last = null; if (cells.size && !raf) raf = requestAnimationFrame(draw); }, { passive: true });
  }

  // "Three worlds" wheel: rotates one step (60deg) clockwise every few seconds.
  const wheel = document.querySelector('.wheel');
  if (wheel) {
    const panels = [...wheel.querySelectorAll('.world')];
    const reduce = matchMedia('(prefers-reduced-motion: reduce)');
    let rot = 60, inView = false, paused = false, timer = null;

    // Only the three panels in the upper half are reachable by keyboard / screen readers.
    const sync = () => {
      wheel.style.setProperty('--rot', rot + 'deg');
      panels.forEach((p) => {
        const a = (((parseFloat(p.style.getPropertyValue('--a')) + rot) % 360) + 360) % 360;
        const shown = a === 0 || a === 60 || a === 300;
        p.toggleAttribute('aria-hidden', !shown);
        p.classList.toggle('is-back', !shown);
        p.tabIndex = shown ? 0 : -1;
      });
    };
    const tick = () => { if (inView && !paused && !document.hidden) { rot += 60; sync(); } };
    const start = () => { if (!timer && !reduce.matches) timer = setInterval(tick, 3200); };
    const stop = () => { clearInterval(timer); timer = null; };

    const stage = wheel.closest('.worlds__stage');
    stage.addEventListener('focusin', () => (paused = true));
    stage.addEventListener('focusout', () => (paused = false));
    reduce.addEventListener?.('change', () => (reduce.matches ? stop() : start()));

    if ('IntersectionObserver' in window) {
      new IntersectionObserver(([e]) => { inView = e.isIntersecting; }, { threshold: 0.25 }).observe(stage);
    } else inView = true;

    sync();
    start();
  }

  // Work page filters (work.html#product / #uiux / #graphic)
  const filters = document.querySelector('.filters');
  if (filters) {
    const buttons = [...filters.querySelectorAll('button')];
    const cards = [...document.querySelectorAll('.work-grid .project-card')];
    const apply = (cat) => {
      if (!buttons.some((b) => b.dataset.filter === cat)) cat = 'all';
      buttons.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.filter === cat)));
      cards.forEach((c) => { c.hidden = cat !== 'all' && c.dataset.category !== cat; });
    };
    buttons.forEach((b) => b.addEventListener('click', () => {
      history.replaceState(null, '', b.dataset.filter === 'all' ? location.pathname : `#${b.dataset.filter}`);
      apply(b.dataset.filter);
    }));
    addEventListener('hashchange', () => apply(location.hash.slice(1)));
    apply(location.hash.slice(1));
  }
})();
