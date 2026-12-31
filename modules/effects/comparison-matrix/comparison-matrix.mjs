export function init(root, { data = {}, params = {}, duration = 3, gsap } = {}) {
  const timeline = gsap?.timeline({ paused: true });
  const steps = [...root.querySelectorAll('.step')];
  if (params.mode === 'support') steps.forEach((row,i) => {
    row.children[1].textContent = i % 2 ? '✓ Supported' : '✗ Not supported';
    row.querySelector('.winner').firstChild.textContent = 'Supported ';
  });
  if (params.mode === 'cards') {
    root.querySelector('.panel').style.background = 'transparent';
    steps.forEach(row => {row.style.columnGap='40px'; row.style.minHeight='100px';});
  }
  if (data.title) root.querySelector('h1').textContent = String(data.title);
  if (data.subtitle) root.querySelector('.intro').textContent = String(data.subtitle);
  if (Array.isArray(data.items)) steps.forEach((el, i) => { if (data.items[i] != null) el.textContent = String(data.items[i]); });
  let dead = false;
  const clamp = x => Math.max(0, Math.min(1, x));
  function seek(t) {
    if (dead) return;
    const p = clamp((Number(t) || 0) / Math.max(.01, duration));
    const current = Math.min(steps.length - 1, Math.floor(p * steps.length));
    steps.forEach((el, i) => {
      const reveal = clamp((p - i * .08) / .16);
      el.style.opacity = String(.58 + .42 * reveal);
      el.style.transform = `translateY(${(1 - reveal) * 12}px)`;
      el.classList.toggle('active', i === current && p > .04);
      el.dataset.state = i < current ? 'spoken' : i === current ? 'current' : 'upcoming';
      const delta = el.querySelector('.delta');
      if (delta) { delta.style.opacity = String(i === current ? clamp((p * steps.length - i) * 4) : 0); delta.style.transform = `scale(${i === current ? 1 : .9})`; }
      const badge = el.querySelector('.badge');
      if (badge) badge.style.opacity = String(clamp((p - i * .08 - .07) / .1));
      const bar = el.querySelector('.bar');
      if (bar) bar.style.transform = `scaleX(${.65 + .35 * reveal})`;
    });
    steps.forEach((el,i) => {el.classList.remove('active'); el.querySelector('.winner')?.classList.toggle('active', i===current);});
  }
  seek(0);
  const ready = document.fonts.ready.then(() => { if (!dead) seek(0); });
  return { timeline, ready, seek, destroy() { if (dead) return; dead = true; timeline?.kill(); root.replaceChildren(); } };
}
