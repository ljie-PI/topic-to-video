export function init(root, { data = {}, params = {}, duration = 3, gsap } = {}) {
  const timeline = gsap?.timeline({ paused: true });
  const steps = [...root.querySelectorAll('.step')];
  if (params.mode === 'qa') {
    root.querySelector('.seal').textContent = 'Q & A';
    steps[0].textContent = 'Q: Can every frame be reproduced?';
    steps[1].textContent = 'A: Yes. Use local assets and an absolute-time timeline.';
    steps[2].textContent = 'One question. One answer. No competing callouts.';
  } else if (params.mode === 'quote') {
    root.querySelector('.seal').textContent = 'QUOTATION';
    steps[0].textContent = String(data.quote || '“The same inputs produce the same result.”');
    steps[1].textContent = String(data.context || 'Keep the original wording and attribute the source.');
    steps[2].textContent = String(data.attribution || 'Illustrative quote · replace with a verified author / paper citation');
  } else if (params.mode === 'callout') {
    root.querySelector('.seal').textContent = 'KEY TAKEAWAY';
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
    steps.forEach((el,i) => { el.classList.remove('active'); el.style.transform = 'none'; el.style.opacity = '1'; el.style.clipPath = `inset(0 ${Math.round(100 * (1-clamp((p-i*.08)/.25)))}% 0 0)`; });
  }
  seek(0);
  const ready = document.fonts.ready.then(() => { if (!dead) seek(0); });
  return { timeline, ready, seek, destroy() { if (dead) return; dead = true; timeline?.kill(); root.replaceChildren(); } };
}
