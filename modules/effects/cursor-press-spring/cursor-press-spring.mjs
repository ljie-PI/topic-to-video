import { addCursorClickRipple } from '../shared/markers.mjs';
import { createPrng, clamp01, smoothstep } from '../shared/deterministic.mjs';

export function init(root, { params = {}, data = {}, duration = 3, gsap }) {
  const timeline = gsap.timeline({ paused: true });
  const button = root.querySelector('button'), overlay = root.querySelector('.overlay');
  const variant = ['ripple', 'press', 'spring-burst'].includes(params.variant) ? params.variant : 'spring-burst';
  const pressAt = Math.max(.45, Math.min(duration-.9, Number(params.pressAt) || 1.05));
  const pressDuration = .18, release = pressAt + pressDuration;
  const label = data.label || 'Approve update', done = data.doneLabel || 'Update approved';
  button.textContent = label;
  const random = createPrng(params.seed ?? 29), particles = [];
  let dead = false, click, center;
  const ready = document.fonts.ready.then(() => {
    if (dead) return;
    const r = root.getBoundingClientRect(), b = button.getBoundingClientRect();
    const sx = root.clientWidth/r.width, sy = root.clientHeight/r.height;
    center = { x: (b.x-r.x+b.width*.5)*sx, y: (b.y-r.y+b.height*.5)*sy };
    click = addCursorClickRipple(timeline, overlay, { from: {x: 400, y: 800}, to: center,
      moveAt: .2, moveDuration: .65, pressAt, pressDuration, targetEl: button });
    click.cursor.className = 'cursor'; click.ripple.className = 'ripple';
    if (variant === 'spring-burst') for (let i=0; i<18; i++) {
      const el = document.createElement('i'); el.className = 'particle'; overlay.append(el);
      particles.push({el, angle: i/18*Math.PI*2+(random()-.5)*.16, distance: 330+random()*180, size: 7+random()*9});
    }
    seek(0);
  });
  function seek(t) {
    if (dead || !click) return;
    t = Math.max(0, Math.min(duration, t)); timeline.seek(t, false);
    // Explicit closed-form writes also make the first frame and reverse-to-zero exact.
    const p = smoothstep((t-.2)/.65);
    const down = clamp01((t-pressAt)/pressDuration), r = clamp01((t-release)/.35), q = r-1;
    const back = 1+2.6*q*q*q+1.6*q*q;
    const scale = t < pressAt ? 1 : t < release ? 1-.1*down : .9+.1*back;
    click.cursor.style.transform = `translate(${400+(center.x-400)*p}px,${800+(center.y-800)*p}px) scale(${scale})`;
    button.style.transform = `scale(${scale})`;
    button.style.setProperty('--action-depth', `calc(var(--rest-depth) * ${1-(1-scale)*7})`);
    button.style.background = t < release ? 'var(--c-focus)' : 'var(--c-positive-solid)';
    button.textContent = t < release ? label : done;
    const u = clamp01((t-release)/.6), active = t > release && u < 1;
    click.ripple.style.opacity = active ? String(.35*Math.sin(Math.PI*u)) : '0';
    click.ripple.style.transform = `translate(-50%,-50%) scale(${active ? .2+u*7 : 0})`;
    for (const {el, angle, distance, size} of particles) {
      const v = clamp01((t-release)/.7), visible = t > release && v < 1;
      el.style.opacity = visible ? String((1-v)*(1-v)) : '0';
      el.style.width = el.style.height = `${size}px`;
      el.style.transform = `translate(${center.x+Math.cos(angle)*distance*v}px,${center.y+Math.sin(angle)*distance*v+55*v*v}px) scale(${visible ? 1-v*.5 : 0})`;
    }
  }
  return { timeline, ready, seek, destroy() { dead = true; timeline.kill(); root.replaceChildren(); } };
}
