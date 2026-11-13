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
