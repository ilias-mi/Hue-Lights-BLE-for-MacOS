const ICONS = {
  bulb: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2a7 7 0 0 0-4 12.74V17a1 1 0 0 0 1 1h6a1 1 0 0 0 1-1v-2.26A7 7 0 0 0 12 2Zm-3 18h6v1a1 1 0 0 1-1 1h-4a1 1 0 0 1-1-1v-1Z"/></svg>',
  sun: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="12" cy="12" r="4" fill="currentColor"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>',
  thermo: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M14 14.76V4a2 2 0 0 0-4 0v10.76a4 4 0 1 0 4 0Z"/></svg>',
  bulbOff: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2.8a6.2 6.2 0 0 0-3.6 11.25c.5.37.85.95.85 1.6V17h5.5v-1.35c0-.65.35-1.23.85-1.6A6.2 6.2 0 0 0 12 2.8Z"/><path d="M9.5 20.5h5"/></svg>',
  chev: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"/></svg>',
  plus: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>',
  power: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M12 3v8"/><path d="M6.3 7.3a8 8 0 1 0 11.4 0"/></svg>',
};
// Light icons (24px stroke drawings). The bulb also has a filled variant for the lit state.
const LIGHT_ICONS = {
  bulb: ['Bulb', '<path d="M12 2.8a6.2 6.2 0 0 0-3.6 11.25c.5.37.85.95.85 1.6V17h5.5v-1.35c0-.65.35-1.23.85-1.6A6.2 6.2 0 0 0 12 2.8Z"/><path d="M9.5 20.5h5"/>'],
  desk: ['Desk lamp', '<path d="M3.5 21h9"/><path d="M8 21 5.5 14"/><path d="M5.5 14 11 9"/><path d="M9.6 7.2 14.4 3.4 20 9.6 13 11.2Z"/><path d="M14.4 13.4a2.1 2.1 0 0 0 2.8-2.6"/>'],
  table: ['Table lamp', '<path d="M7.5 3.5h9l3 7.5h-15l3-7.5Z"/><path d="M10 14.5a2 2 0 0 1 4 0V18h-4v-3.5Z"/><path d="M8 21h8"/>'],
  floor: ['Floor lamp', '<path d="M8.5 2.5h7l2.5 6h-12l2.5-6Z"/><path d="M12 8.5V21"/><path d="M8.5 21h7"/>'],
  pendant: ['Pendant', '<path d="M12 2v5"/><path d="M4.5 15a7.5 7.5 0 0 1 15 0h-15Z"/><path d="M10 18.2a2 2 0 0 0 4 0"/>'],
  ceiling: ['Ceiling light', '<path d="M4 4h16"/><path d="M6 4a6 6 0 0 0 12 0"/><path d="M12 13v2M7.5 12l-1 1.6M16.5 12l1 1.6"/>'],
  spot: ['Spotlight', '<path d="M6.2 4.6 15.8 9.1 12.9 15.3 3.3 10.8Z"/><path d="M14.4 12.2 18 14"/><path d="M17 21v-7.5"/><path d="M14 21h6"/>'],
  bar: ['Light bar', '<rect x="3" y="7" width="18" height="5.5" rx="2.75"/><path d="M12 12.5V18"/><path d="M8.5 21h7"/>'],
  strip: ['Lightstrip', '<path d="M3 15.5c2.2 0 3-7 6-7s3.5 7 6 7 3.4-7 6-7"/>'],
  candle: ['Candle bulb', '<path d="M12 2.5c1.6 2 2.3 3.2 2.3 4.3a2.3 2.3 0 0 1-4.6 0c0-1.1.7-2.3 2.3-4.3Z"/><rect x="8.5" y="11" width="7" height="10.5" rx="1.6"/>'],
  globe: ['Globe', '<circle cx="12" cy="10" r="7"/><path d="M12 17v4"/><path d="M8.5 21h7"/>'],
  sconce: ['Wall light', '<path d="M4.5 4v16"/><path d="M4.5 12H8"/><path d="M9.5 6.5h6l2.5 7h-11l2.5-7Z"/><path d="M12.5 13.5v3"/>'],
  chandelier: ['Chandelier', '<path d="M12 2v5"/><path d="M4 10.5c0 2.2 3.6 3.5 8 3.5s8-1.3 8-3.5"/><path d="M4 10.5V8M20 10.5V8M12 7v7"/><path d="M4 6.2v.3M20 6.2v.3"/><path d="M9.5 18h5"/><path d="M12 14v4"/>'],
  downlight: ['Downlight', '<path d="M3 5h18"/><path d="M7 5v2a5 5 0 0 0 10 0V5"/><path d="M8.5 16.5 7 20M12 17v4M15.5 16.5 17 20"/>'],
  post: ['Garden light', '<path d="M8 4.5h8l-1.6 5H9.6L8 4.5Z"/><path d="M12 2.5v2"/><path d="M12 9.5V21"/><path d="M9 21h6"/>'],
  lantern: ['Lantern', '<path d="M9.5 3h5"/><path d="M12 3v2"/><path d="M8 5.5h8l-1 12.5H9L8 5.5Z"/><path d="M8 18h8"/><path d="M10.5 21h3"/>'],
  star: ['Star', '<path d="M12 3.2l2.6 5.3 5.8.8-4.2 4.1 1 5.8-5.2-2.7-5.2 2.7 1-5.8-4.2-4.1 5.8-.8L12 3.2Z"/>'],
  heart: ['Heart', '<path d="M12 20s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 7.4 4.3 4.3 0 0 1 19.5 10c0 5.4-7.5 10-7.5 10Z"/>'],
  plant: ['Plant', '<path d="M12 20v-7"/><path d="M12 13c0-4 2.5-6.5 7-6.5 0 4.5-2.5 6.5-7 6.5Z"/><path d="M12 15c0-3-2-5-5.5-5 0 3.5 2 5 5.5 5Z"/><path d="M8 20h8l-1 2H9l-1-2Z"/>'],
  tv: ['TV', '<rect x="3" y="4.5" width="18" height="12" rx="2"/><path d="M9 20.5h6"/>'],
  moon: ['Night light', '<path d="M19.5 14.5A7.5 7.5 0 0 1 9.5 4.5a7.5 7.5 0 1 0 10 10Z"/>'],
  sun: ['Sun', '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2M12 19.5v2M4.6 4.6 6 6M18 18l1.4 1.4M2.5 12h2M19.5 12h2M4.6 19.4 6 18M18 6l1.4-1.4"/>'],
  bed: ['Bedroom', '<path d="M3 18.5V6.5"/><path d="M3 14.5h18v4"/><path d="M21 14.5V12a2.5 2.5 0 0 0-2.5-2.5H11v5"/><circle cx="7" cy="12" r="1.6"/>'],
  sofa: ['Living room', '<path d="M5.5 11V8.5a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2V11"/><path d="M3 12.5a1.5 1.5 0 0 1 3 0V14h12v-1.5a1.5 1.5 0 0 1 3 0V17.5H3v-5Z"/><path d="M5 17.5v2M19 17.5v2"/>'],
  kitchen: ['Kitchen', '<path d="M4.5 10.5h15v5.5a4 4 0 0 1-4 4h-7a4 4 0 0 1-4-4v-5.5Z"/><path d="M2 10.5h2.5M19.5 10.5H22"/><path d="M9.5 7c0-1 .8-1.5.8-2.5M13.7 7c0-1 .8-1.5.8-2.5"/>'],
  bath: ['Bathroom', '<path d="M3 12h18v1.5a5.5 5.5 0 0 1-5.5 5.5h-7A5.5 5.5 0 0 1 3 13.5V12Z"/><path d="M6 12V6a1.8 1.8 0 0 1 3.4-.8"/><path d="M7 19l-1 2M17 19l1 2"/>'],
  door: ['Hallway', '<path d="M6 21V4.5a1.5 1.5 0 0 1 1.5-1.5h9A1.5 1.5 0 0 1 18 4.5V21"/><path d="M4 21h16"/><path d="M14.5 12h.01"/>'],
  book: ['Reading', '<path d="M12 6.5c-1.8-1.5-4.6-2-8-1.5v13c3.4-.5 6.2 0 8 1.5"/><path d="M12 6.5c1.8-1.5 4.6-2 8-1.5v13c-3.4-.5-6.2 0-8 1.5"/><path d="M12 6.5v13"/>'],
  plug: ['Smart plug', '<path d="M9 3v4M15 3v4"/><path d="M6.5 7h11v3.5a5.5 5.5 0 0 1-11 0V7Z"/><path d="M12 16v5"/>'],
  tree: ['Tree', '<path d="M12 3 6.5 10.5h3l-4 6h13l-4-6h3L12 3Z"/><path d="M12 16.5V21"/>'],
  gamepad: ['Gaming', '<path d="M7.5 8h9a4.5 4.5 0 0 1 4.4 5.3l-.5 2.6a2.3 2.3 0 0 1-3.9 1.2L14.7 15H9.3l-1.8 2.1a2.3 2.3 0 0 1-3.9-1.2l-.5-2.6A4.5 4.5 0 0 1 7.5 8Z"/><path d="M8.5 10.5v3M7 12h3"/><path d="M15.5 11.5h.01M17 13h.01"/>'],
  music: ['Music', '<path d="M9 18V5.5l11-2V16"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="17.5" cy="16" r="2.5"/>'],
};
function iconSvg(name, lit) {
  if ((name || 'bulb') === 'bulb' && lit) return ICONS.bulb;  // the classic filled bulb
  const d = (LIGHT_ICONS[name] || LIGHT_ICONS.bulb)[1];
  return `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${lit ? 2.1 : 1.8}" stroke-linecap="round" stroke-linejoin="round">${d}</svg>`;
}
const bulbMarkup = name => `<span class="lit">${iconSvg(name, true)}</span><span class="unlit">${iconSvg(name, false)}</span>`;

const $ = (sel, root = document) => root.querySelector(sel);
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const cap = s => s.charAt(0).toUpperCase() + s.slice(1);
const fillIcons = root => root.querySelectorAll('[data-icon]').forEach(el => { if (!el.innerHTML) el.innerHTML = ICONS[el.dataset.icon]; });

function post(action, data = {}) {
  const h = window.webkit && window.webkit.messageHandlers && window.webkit.messageHandlers.hue;
  if (h) h.postMessage(JSON.stringify({ action, ...data }));
}

// ---------- colour maths (returns "r g b" for use in rgb(var(--c) / a)) ----------
function kelvinRgb(k) {
  const t = k / 100;
  let r, g, b;
  if (t <= 66) { r = 255; g = 99.4708025861 * Math.log(t) - 161.1195681661; }
  else { r = 329.698727446 * Math.pow(t - 60, -0.1332047592); g = 288.1221695283 * Math.pow(t - 60, -0.0755148492); }
  b = t >= 66 ? 255 : t <= 19 ? 0 : 138.5177312231 * Math.log(t - 10) - 305.0447927307;
  return [r, g, b].map(v => Math.round(Math.min(255, Math.max(0, v))));
}
function xyRgb(x, y) {
  if (!y) return [255, 255, 255];
  const Y = 1, X = (Y / y) * x, Z = (Y / y) * (1 - x - y);
  let rgb = [X * 1.656492 - Y * 0.354851 - Z * 0.255038,
             -X * 0.707196 + Y * 1.655397 + Z * 0.036152,
             X * 0.051713 - Y * 0.121364 + Z * 1.011530];
  const m = Math.max(...rgb);
  return rgb.map(c => Math.max(0, c / m))
            .map(c => c <= 0.0031308 ? 12.92 * c : 1.055 * Math.pow(c, 1 / 2.4) - 0.055)
            .map(c => Math.round(Math.min(1, c) * 255));
}
const rgbStr = a => a.join(' ');
const hexRgb = hex => [1, 3, 5].map(i => parseInt(hex.slice(i, i + 2), 16));
// readable glyph/text colour on a lit item of this colour
const inkFor = ([r, g, b]) => (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255 > 0.5 ? 'rgba(0, 0, 0, 0.68)' : 'rgba(255, 255, 255, 0.95)';
function lightRgb(l) {
  if (l.mode === 'xy' && l.xy) return xyRgb(l.xy[0], l.xy[1]);
  return kelvinRgb(l.kelvin || 2700);
}

// ---------- optimistic UI: ignore server values for controls the user just touched ----------
const touched = {};
const touch = key => (touched[key] = Date.now());
const fresh = key => Date.now() - (touched[key] || 0) < 1800;

// ---------- light pad ----------
// One control per light (and one for all lights): up/down = brightness, left/right = colour temperature
// (warm → cool), or hue in colour mode. The light's icon is the handle:
//   tap the icon        → switch on/off (it keeps its spot, so on again restores the setting)
//   drag the icon       → brightness and warmth/hue; an axis only changes once the pointer really moves along it,
//                         so a straight vertical drag never changes the colour
//   tap elsewhere       → move the light there (both axes) and switch it on
//   keyboard            → ↑/↓ brightness, ←/→ warmth/hue (Shift = bigger steps), Space toggles
// Values show in a readout only while adjusting. Presets form a faint grid (lines + sinks) that catches the
// orb's light; they are magnetic, with a haptic tick, and a tap near a sink or line snaps to it.
const clamp01 = v => Math.min(1, Math.max(0, v));
// Set a CSS custom property only when it changes. Card-level ones (--c, --bri) restyle every control in the
// card (the glass look derives from --c), so rewriting an unchanged value on every pointer move is costly.
const setVar = (el, name, val) => { val = String(val); if (el['_' + name] !== val) { el['_' + name] = val; el.style.setProperty('--' + name, val); } };
const PAD_INSET = 6;  // px between the orb and the pad's edge (the .pad --E in the CSS)
// brightness presets: horizontal grid lines, magnetic like the white presets
// Night is the lowest a light goes (1%): the pad's bottom edge, so a drag or tap there reaches it
const BRI_PRESETS = [{ n: 'night', v: 1 }, { n: 'dim', v: 25 }, { n: 'medium', v: 50 }, { n: 'bright', v: 75 }, { n: 'full', v: 100 }];
const nearBri = (raw, tol) => BRI_PRESETS.find(p => Math.abs(p.v - raw) <= tol);
// The pad's x axis: white (colour temperature in kelvin) or colour (hue in degrees), or none (brightness only)
const axisCache = new Map();  // axes are looked up on every pointer move, so build each one once
// ends: more temperatures to mark as presets (the shared pad: where each light stops)
const ctAxis = ([lo, hi], ends = []) => {
  const marks = [...new Set(ends)].sort((a, b) => a - b), id = `ct${lo}-${hi}:${marks}`;
  return axisCache.get(id) ?? axisCache.set(id, { kind: 'ct', lo, hi, step: 50, key: 50, marks, presets: presetList([lo, hi], marks) }).get(id);
};
// colour: presets (grid lines, magnetic) at the hues of the named colours
const hueAxis = () => axisCache.get('hue') ?? axisCache.set('hue', { kind: 'hue', lo: 0, hi: 360, step: 1, key: 3,
  presets: Object.entries(state.colours).map(([n, hex]) => ({ n, k: rgbHs(hexRgb(hex)).h })) }).get('hue');
const LINE_REACH = 80;  // px: how far a grid line catches the orb's light
// axis(): the current x axis (or null); commitX: kelvin or hue
function makePad(pad, { key, axis, toggle, preview, commitBri, commitX }) {
  const bulb = $('.bulb', pad), readout = $('.readout', pad);
  const card = pad.closest('.card');
  let drag = null, frame = 0, pend = {}, hideTimer = 0, flashTimer = 0, snapped = null, snappedB = null;
  pad._on = false; pad._bri = 50; pad._v = null;
  pad.insertAdjacentHTML('beforeend', '<i class="aim"></i>');  // where a click would put the light

  const fxOf = v => { const a = axis(); return v == null || !a ? 0.5 : clamp01((v - a.lo) / (a.hi - a.lo)); };
  const presets = () => axis()?.presets ?? [];
  let geo = null;  // pad size and orb radius, measured once per resize
  new ResizeObserver(() => (geo = null)).observe(pad);
  const size = () => {
    if (geo) return geo;
    const g = { w: pad.offsetWidth, h: pad.offsetHeight, R: bulb.offsetWidth / 2 };
    if (g.w) geo = g;  // not yet laid out (built off-page, or hidden): measure again next time
    return g;
  };
  const edge = () => size().R + PAD_INSET;  // where the orb's centre stops
  // snap tolerances for a pointer distance in px: {v: axis units, b: brightness %}
  const tol = px => {
    const E = edge(), a = axis() || { lo: 0, hi: 1 };
    return { v: px / Math.max(1, size().w - 2 * E) * (a.hi - a.lo), b: px / Math.max(1, size().h - 2 * E) * 99 };
  };
  const nearV = (raw, t) => presets().find(p => Math.abs(p.k - raw) <= t);
  // The grid catches the orb's light: lines glow nearest the orb (--catch), the line it sits on lights up
  // end to end (--full), and sinks fill with light. Values only change style when they actually change.
  const catchLight = (on, bri, xf, yf) => {
    const E = edge(), W = size().w - 2 * E, H = size().h - 2 * E;
    if (W <= 0) return;
    const lit = on ? 0.3 + 0.7 * bri / 100 : 0;
    (pad._lines || []).forEach(ln => {
      const d = Math.abs(ln.f - (ln.v ? xf : yf)) * (ln.v ? W : H);
      setVar(ln.el, 'catch', (lit * Math.pow(clamp01(1 - d / LINE_REACH), 1.2)).toFixed(3));
      setVar(ln.el, 'full', on && d < 1 ? 1 : 0);
      // the far wall faces the orb and catches its light (+1: right of / below the orb)
      setVar(ln.el, 'side', ln.v ? (ln.f >= xf ? 1 : -1) : (ln.f <= yf ? 1 : -1));
    });
    (pad._sinks || []).forEach(sk => {
      const dx = (sk.fx - xf) * W, dy = (yf - sk.fy) * H, d = Math.hypot(dx, dy);
      setVar(sk.el, 'catch', (lit * Math.pow(clamp01(1 - d / 80), 1.6)).toFixed(3));
      // light enters the well from the orb's side and lands on the inner wall facing it
      setVar(sk.el, 'sx', d ? (dx / d).toFixed(2) : 0);
      setVar(sk.el, 'sy', d ? (dy / d).toFixed(2) : 0);
    });
  };

  // exact: unrounded {x, y} while dragging, so the orb stays under the pointer
  const show = (on, bri, v, exact) => {
    pad._on = on; pad._bri = bri; pad._v = v;
    const xf = exact?.x ?? fxOf(v), yf = exact?.y ?? (bri - 1) / 99;
    setVar(pad, 'x', xf);
    setVar(pad, 'y', yf);
    catchLight(on, bri, xf, yf);
    setVar(card, 'bri', on ? bri / 100 : 0);
    const a = axis();
    pad.setAttribute('aria-valuetext', on ? `${bri}%` + (v != null && a ? a.kind === 'hue' ? `, ${hueName(v)}` : `, ${v} kelvin` : '') : 'Off');
  };
  const reveal = (bri, v) => {
    const a = axis();
    const bname = BRI_PRESETS.find(p => p.v === bri)?.n;
    let x = '';
    if (v != null && a?.kind === 'hue') x = `<span class="sep"></span>${cap(presets().find(p => p.k === v)?.n || hueName(v))}`;
    else if (v != null && a) {
      const name = presets().find(p => p.k === v)?.n;
      x = `<span class="sep"></span>${v}<small>K</small>${name ? `<em>${cap(name)}</em>` : ''}`;
    }
    readout.innerHTML = `${bri}<small>%</small>` + (bname ? `<em>${cap(bname)}</em>` : '') + x;
    readout.classList.toggle('left', fxOf(v) > 0.5);  // on the side away from the orb
    readout.classList.add('show');
    clearTimeout(hideTimer);
  };
  const hideSoon = () => { clearTimeout(hideTimer); hideTimer = setTimeout(() => readout.classList.remove('show'), 1400); };
  const flash = () => {
    pad.classList.remove('flash');
    void pad.offsetWidth;  // restart the animation
    pad.classList.add('flash');
    clearTimeout(flashTimer);
    flashTimer = setTimeout(() => pad.classList.remove('flash'), 750);
  };
  const flip = () => {
    const on = !pad._on;
    touch(key + ':pow');
    show(on, pad._bri, pad._v);
    toggle(on);
  };
  const send = () => {
    if (pend.bri != null) commitBri(pend.bri);
    if (pend.v != null) commitX(pend.v);
  };
  const touchAll = () => { touch(key + ':pow'); touch(key + ':bri'); touch(key + ':k'); };

  // pointer → fractions of the orb centre's travel
  const fracAt = e => {
    const r = pad.getBoundingClientRect(), E = edge();
    return {
      x: clamp01((e.clientX - drag.gx - r.left - E) / (r.width - 2 * E)),
      y: clamp01(1 - (e.clientY - drag.gy - r.top - E) / (r.height - 2 * E)),
    };
  };
  const apply = f => {
    const a = axis();
    const t = tol(drag.tap ? 5 : 4);  // a tap snaps a little more generously, so sinks are easy to hit
    let bri = drag.bri0, y = (bri - 1) / 99;
    if (drag.axY) {
      const nb = nearBri(1 + f.y * 99, t.b);  // magnetic brightness presets
      if (nb && nb.v !== snappedB) post('haptic');
      snappedB = nb ? nb.v : null;
      bri = nb ? nb.v : Math.round(1 + f.y * 99);
      y = nb ? (nb.v - 1) / 99 : f.y;
    }
    let v = drag.v0, x = fxOf(drag.v0);
    if (drag.axX && a) {
      const raw = a.lo + f.x * (a.hi - a.lo);
      const near = nearV(raw, t.v);  // magnetic white presets
      if (near && near.k !== snapped) post('haptic');
      snapped = near ? near.k : null;
      v = near ? near.k : Math.round(raw / a.step) * a.step;
      x = near ? fxOf(near.k) : f.x;
    }
    touchAll();
    show(true, bri, v, { x, y });
    reveal(bri, v);
    preview({ bri, v, briChanged: drag.axY, xChanged: drag.axX });
    pend = { bri: drag.axY ? bri : null, v: drag.axX ? v : null };
    if (!frame) frame = requestAnimationFrame(() => { frame = 0; send(); });
  };

  // is the pointer on the orb? (no slack: neighbouring presets stay clickable)
  const overOrb = e => {
    const b = bulb.getBoundingClientRect();
    return Math.hypot(e.clientX - (b.left + b.width / 2), e.clientY - (b.top + b.height / 2)) <= b.width / 2;
  };
  pad.addEventListener('pointerdown', e => {
    if (e.button !== 0 || e.target.closest('button, input')) return;
    const b = bulb.getBoundingClientRect(), cx = b.left + b.width / 2, cy = b.top + b.height / 2;
    const onOrb = overOrb(e);
    pad.classList.toggle('orb-press', onOrb);
    drag = {
      x0: e.clientX, y0: e.clientY, onOrb, moved: false, axX: false, axY: false,
      gx: onOrb ? e.clientX - cx : 0, gy: onOrb ? e.clientY - cy : 0,  // grabbing the orb keeps its offset
      bri0: pad._bri, v0: pad._v,
    };
    snapped = pad._v; snappedB = pad._bri;
    pad.setPointerCapture(e.pointerId);
  });
  pad.addEventListener('pointermove', e => {
    if (!drag) {  // hovering: the orb responds, or light up the lines (and sink) a tap here would snap to
      const orb = overOrb(e);
      pad.classList.toggle('orb-hover', orb);
      if (orb) { pad.classList.remove('aiming'); pad.querySelectorAll('.hover').forEach(t => t.classList.remove('hover')); return; }
      const r = pad.getBoundingClientRect(), E = edge(), a = axis(), t = tol(5);
      const fx = clamp01((e.clientX - r.left - E) / (r.width - 2 * E)), fy = clamp01(1 - (e.clientY - r.top - E) / (r.height - 2 * E));
      const near = a && nearV(a.lo + fx * (a.hi - a.lo), t.v);
      const nb = nearBri(1 + fy * 99, t.b);
      // a ring where a click would put the light (snapped like the click; no x axis: on the orb's track)
      setVar(pad, 'ax', !a ? 0.5 : near ? fxOf(near.k) : fx);
      setVar(pad, 'ay', nb ? (nb.v - 1) / 99 : fy);
      pad.classList.add('aiming');
      pad.querySelectorAll('.gl.v').forEach(g => g.classList.toggle('hover', !!near && +g.dataset.k === near.k));
      pad.querySelectorAll('.gl.h').forEach(g => g.classList.toggle('hover', !!nb && +g.dataset.b === nb.v));
      pad.querySelectorAll('.sink').forEach(sk => sk.classList.toggle('hover', !!nb && +sk.dataset.b === nb.v
        && (presets().length ? !!near && +sk.dataset.k === near.k : true)));
      return;
    }
    const dx = e.clientX - drag.x0, dy = e.clientY - drag.y0;
    if (!drag.moved && Math.hypot(dx, dy) < 4) return;  // a little wobble during a tap isn't a drag
    if (!drag.moved) { drag.moved = true; pad.classList.add('dragging'); }
    if (Math.abs(dx) > 8 && axis()) drag.axX = true;
    if (Math.abs(dy) > 5) drag.axY = true;
    if (drag.axX || drag.axY) apply(fracAt(e));
  });
  pad.addEventListener('pointerup', e => {
    pad.classList.remove('orb-press');
    if (!drag) return;
    if (!drag.moved) {
      if (drag.onOrb) { drag = null; flip(); return; }
      Object.assign(drag, { axX: !!axis(), axY: true, tap: true });  // tap on the pad: move the light there
      apply(fracAt(e));
    }
    if (frame) { cancelAnimationFrame(frame); frame = 0; }
    if (drag.axX || drag.axY) { send(); flash(); }
    drag = null;
    pad.classList.remove('dragging');
    hideSoon();
  });
  pad.addEventListener('pointercancel', () => { drag = null; pad.classList.remove('dragging', 'orb-press'); hideSoon(); });
  pad.addEventListener('pointerleave', () => {
    pad.classList.remove('orb-hover', 'aiming');
    pad.querySelectorAll('.hover').forEach(t => t.classList.remove('hover'));
  });
  pad.addEventListener('keydown', e => {
    if (e.target !== pad) return;
    if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); flip(); return; }
    const a = axis(), step = e.shiftKey ? 10 : 1;
    let bri = pad._bri, v = pad._v ?? (a ? Math.round((a.lo + a.hi) / 2 / a.step) * a.step : null), axX = false, axY = false;
    if (e.key === 'ArrowUp') { bri = Math.min(100, bri + step); axY = true; }
    if (e.key === 'ArrowDown') { bri = Math.max(1, bri - step); axY = true; }
    if (e.key === 'ArrowRight' && a) { v = Math.min(a.hi, v + a.key * step); axX = true; }
    if (e.key === 'ArrowLeft' && a) { v = Math.max(a.lo, v - a.key * step); axX = true; }
    if (!axX && !axY) return;
    e.preventDefault();
    touchAll();
    const shownV = axX ? v : pad._v;
    show(true, bri, shownV);
    reveal(bri, shownV);
    hideSoon();
    preview({ bri, v, briChanged: axY, xChanged: axX });
    if (axY) commitBri(bri);
    if (axX) commitX(v);
    flash();
  });

  // values from the lights; skipped for whatever the user is adjusting right now
  pad.sync = ({ on, bri, v }) => {
    if (drag && drag.moved) return;
    show(fresh(key + ':pow') ? pad._on : on,
         fresh(key + ':bri') ? pad._bri : (bri || pad._bri),
         fresh(key + ':k') ? pad._v : v);
  };
  // set from elsewhere (the All Lights pad moving every light)
  pad.force = ({ bri, v }) => {
    if (bri != null) touch(key + ':bri');
    if (v !== undefined) touch(key + ':k');
    touch(key + ':pow');
    show(true, bri ?? pad._bri, v !== undefined ? v : pad._v);
  };
  // The preset grid (lines + sinks) and the background for the current axis; call when it changes.
  pad.setTicks = () => {
    pad.querySelectorAll('.gl, .sink').forEach(t => t.remove());
    const a = axis();
    pad.classList.toggle('hue', a?.kind === 'hue');
    pad.style.setProperty('--grad', !a ? 'var(--track), var(--track)' : a.kind === 'hue' ? HUE_GRADIENT : tempGradient([a.lo, a.hi]));
    const ks = presets().map(p => ({ k: p.k, f: (p.k - a.lo) / (a.hi - a.lo) }));
    // sinks sit where lines cross (white only: the colour lines are too uneven, cyan and blue nearly touch);
    // without an x axis there's one column on the orb's track
    const cols = a?.kind === 'hue' ? [] : ks.length ? ks : a ? [] : [{ k: '', f: 0.5 }];
    const bs = BRI_PRESETS.map(p => ({ b: p.v, f: (p.v - 1) / 99 }));
    // one white only (no x axis): a single vertical groove down the middle, the track the orb moves along
    const vs = a ? ks : cols;
    pad.insertAdjacentHTML('afterbegin',
      vs.map(c => `<i class="gl v" data-k="${c.k}" style="--f:${c.f}"></i>`).join('')
      + bs.map(r => `<i class="gl h" data-b="${r.b}" style="--f:${r.f}"></i>`).join('')
      + bs.flatMap(r => cols.map(c => `<i class="sink" data-k="${c.k}" data-b="${r.b}" style="--fx:${c.f}; --fy:${r.f}"></i>`)).join(''));
    pad._lines = [...pad.querySelectorAll('.gl')].map(el => ({ el, v: el.classList.contains('v'), f: +el.style.getPropertyValue('--f') }));
    pad._sinks = [...pad.querySelectorAll('.sink')].map(el => ({ el, fx: +el.style.getPropertyValue('--fx'), fy: +el.style.getPropertyValue('--fy') }));
    catchLight(pad._on, pad._bri, fxOf(pad._v), (pad._bri - 1) / 99);
  };
  show(false, 50, null);
  return pad;
}

// Horizontal chip row: sideways trackpad swipes and Shift+wheel scroll natively; click-and-drag scrolls too
// (a drag doesn't trigger the chip under the pointer). The edge fades are CSS (.hscroll).
function makeScroller(row) {
  // Sideways input scrolls the row here rather than relying on WebKit's native overflow scrolling, which
  // didn't move the row in the popover: a sideways trackpad swipe (deltaX) or Shift+wheel. A vertical wheel
  // is left alone so it always scrolls the panel (turning it sideways trapped the panel's scrolling whenever
  // the pointer was over this row).
  row.addEventListener('wheel', e => {
    const dx = Math.abs(e.deltaX) > Math.abs(e.deltaY) ? e.deltaX : e.shiftKey ? e.deltaY : 0;
    if (!dx || row.scrollWidth <= row.clientWidth) return;
    e.preventDefault();
    row.scrollLeft += e.deltaMode === 1 ? dx * 16 : dx;  // lines → px for line-based wheels
  }, { passive: false });
  let drag = null, suppress = false;
  row.addEventListener('pointerdown', e => { if (e.button === 0) drag = { x: e.clientX, left: row.scrollLeft, id: e.pointerId, moved: false }; });
  row.addEventListener('pointermove', e => {
    if (!drag) return;
    const dx = e.clientX - drag.x;
    if (!drag.moved && Math.abs(dx) < 4) return;
    if (!drag.moved) { drag.moved = true; row.setPointerCapture(drag.id); row.classList.add('dragging'); }
    row.scrollLeft = drag.left - dx;
  });
  const end = () => {
    if (drag && drag.moved) { suppress = true; setTimeout(() => (suppress = false), 0); }
    drag = null;
    row.classList.remove('dragging');
  };
  row.addEventListener('pointerup', end);
  row.addEventListener('pointercancel', end);
  row.addEventListener('click', e => { if (suppress) { e.stopPropagation(); e.preventDefault(); } }, true);
  row.reveal = btn => {  // scroll a chip into view if it's hidden behind an edge
    if (!btn || !row.clientWidth) return;
    const l = btn.offsetLeft - row.offsetLeft, r = l + btn.offsetWidth;
    if (l < row.scrollLeft + 24 || r > row.scrollLeft + row.clientWidth - 24) row.scrollLeft = l - 24;
  };
}

// ---------- state ----------
let state = null, structure = '';
// Only the layout on screen is drawn: a drag on one layout updates the other's lights too, and drawing the
// hidden one (restyling its cards, or its pad) cost several times the visible one. While a swipe shows both,
// both are drawn (peeking); switching draws the new one (makePager's go).
let peeking = false;
const drawn = page => peeking || !$(page).inert;
const expanded = new Set();
const iconOpen = new Set();  // cards whose icon picker is switched on (kept across rebuilds)
const cards = new Map();   // alias -> { el, refs }
const tempGradient = ([lo, hi]) => {
  const stops = [];
  for (let i = 0; i <= 6; i++) stops.push(`rgb(${rgbStr(kelvinRgb(lo + (hi - lo) * i / 6))})`);
  return stops.join(', ');
};

// ---------- colour mode: hue (pad x axis) and saturation (bar below the pad), at full value ----------
function hsvRgb(h, s) {
  const f = n => { const k = (n + h / 60) % 6; return 1 - s * Math.max(0, Math.min(k, 4 - k, 1)); };
  return [f(5), f(3), f(1)].map(c => Math.round(c * 255));
}
function rgbHs([r, g, b]) {
  const mx = Math.max(r, g, b), d = mx - Math.min(r, g, b);
  let h = 0;
  if (d) h = mx === r ? ((g - b) / d) % 6 : mx === g ? (b - r) / d + 2 : (r - g) / d + 4;
  return { h: Math.round((h * 60 + 360) % 360), s: mx ? d / mx : 0 };
}
const rgbHex = rgb => '#' + rgb.map(c => c.toString(16).padStart(2, '0')).join('');
const HUE_GRADIENT = Array.from({ length: 13 }, (_, i) => `rgb(${rgbStr(hsvRgb(i * 30, 1))})`).join(', ');
const HUE_NAMES = [[15, 'Red'], [45, 'Orange'], [70, 'Yellow'], [100, 'Lime'], [150, 'Green'], [180, 'Teal'], [200, 'Cyan'],
                   [240, 'Blue'], [260, 'Indigo'], [290, 'Purple'], [325, 'Magenta'], [345, 'Pink'], [361, 'Red']];
const hueName = h => HUE_NAMES.find(([end]) => h < end)[1];
const DEFAULT_HS = { h: 28, s: 0.85 };
// The hue/saturation the user picked, per light. A light reports its colour as CIE xy, shifted
// into its gamut, so converting back would move the handle a little; keep the picked values for as long as
// the light still reports the colour it settled on (memo.xy), and remember them while it shows white.
const hsMemo = {};
const isColour = l => l.mode === 'xy' || l.mode === 'rgb';
function hsOf(l) {
  const m = hsMemo[l.alias];
  if (m && l.mode === 'xy' && l.xy && !fresh('col:' + l.alias)) {
    if (!m.xy) m.xy = l.xy.slice();  // the first reading after the change
    if (Math.hypot(l.xy[0] - m.xy[0], l.xy[1] - m.xy[1]) < 0.003) return m;
    delete hsMemo[l.alias];  // changed elsewhere (another app, a switch)
  } else if (m) return m;
  if (l.mode === 'xy' && l.xy) return rgbHs(xyRgb(l.xy[0], l.xy[1]));
  return DEFAULT_HS;
}
const hsRgb = ({ h, s }) => hsvRgb(h, s);
// white or colour, for lights that can do both
const lightMode = l => l.supports?.xy && (isColour(l) || !l.supports.ct) ? 'xy' : 'ct';
const lightAxis = l => lightMode(l) === 'xy' ? hueAxis() : l.supports.ct ? ctAxis(l.range) : null;
const axisKey = a => JSON.stringify(a && [a.kind, a.lo, a.hi, a.marks]);
const segMarkup = id => `<div class="seg" ${id ? `id="${id}"` : ''} role="radiogroup" aria-label="White or colour">`
  + `<button data-mode="ct" role="radio">White</button><button data-mode="xy" role="radio">Colour</button></div>`;
const markSeg = (seg, mode) => seg && seg.querySelectorAll('[data-mode]').forEach(b => {
  b.classList.toggle('active', b.dataset.mode === mode);
  b.setAttribute('aria-checked', b.dataset.mode === mode);
});
// Saturation bar: updates locally on every move, sends at most once a frame (and the final value)
function wireSat(input, { set, commit }) {
  let frame = 0;
  input.addEventListener('input', () => {
    set(input.value / 100);
    if (!frame) frame = requestAnimationFrame(() => { frame = 0; commit(input.value / 100); });
  });
  input.addEventListener('change', () => { cancelAnimationFrame(frame); frame = 0; commit(input.value / 100); });
}
function showSat(bar, hs, freshKey) {
  setVar(bar, 'hue-rgb', rgbStr(hsvRgb(hs.h, 1)));
  setVar(bar, 'sat-rgb', rgbStr(hsRgb(hs)));
  if (!fresh(freshKey)) $('input', bar).value = Math.round(hs.s * 100);
}

const readyLights = () => state.lights.filter(l => l.ready);

$('#addBtn').addEventListener('click', () => post('scan'));
$('#quitBtn').addEventListener('click', () => post('quit'));
fillIcons(document);

// ---------- light cards ----------
function cardStructure(l) {
  return JSON.stringify([l.alias, l.icon, l.ready, l.ready ? [l.supports, l.effects] : l.status]);
}

function buildCard(l) {
  const el = document.createElement('section');
  el.className = 'card light' + (l.ready ? ' padded' : '') + (expanded.has(l.alias) ? ' open' : '');
  el.dataset.alias = l.alias;
  const refs = {};
  const a = l.alias;
  const iconRow = iconRowMarkup(l);

  if (!l.ready) {
    const notPaired = l.status === 'not paired';
    const pairing = /^pairing/.test(l.status);
    const busy = /connecting|waiting/.test(l.status);
    el.innerHTML = `
      <div class="row">
        <div class="bulb">${iconSvg(l.icon, false)}</div>
        <div class="meta"><div class="name">${esc(a)}</div><div class="sub">${esc(statusText(l.status))}</div></div>
        ${pairing ? '<div class="spinner"></div><button class="btn ghost" data-act="cancelPair">Cancel</button>'
          : busy ? '<div class="spinner"></div>'
          : `<button class="btn ${notPaired ? '' : 'ghost'}" data-act="${notPaired ? 'pair' : 'reconnect'}">${notPaired ? 'Pair' : 'Retry'}</button>`}
        <button class="chev" aria-label="More">${ICONS.chev}</button>
      </div>
      ${pairing ? `<div class="hint pairing">Make the light visible in the Hue app (Settings → Voice assistants → Amazon Alexa → <i>Make visible</i>), then click Connect when macOS asks. This keeps trying for two minutes.</div>` : ''}
      <div class="details"><div>
        ${notPaired ? `<div class="hint">Put the light in pairing mode first: Hue app → Settings → Voice assistants → Amazon Alexa → <i>Make visible</i>. Then press Pair and click Connect in the macOS prompt. If it didn't work, just press Pair again.</div>` : ''}
        ${iconRow}
        <div class="actions">${actionLinks()}</div>
      </div></div>`;
  } else {
    const s = l.supports;
    el.innerHTML = `
      <div class="head">
        <div class="title"><span class="name"></span><span class="sub"></span></div>
        ${s.ct && s.xy ? segMarkup() : ''}
        <button class="chev" aria-label="More controls">${ICONS.chev}</button>
      </div>
      <div class="pad" tabindex="0" role="slider"
           aria-label="${esc(a)}. Tap the lamp to turn it on or off; drag it up for brighter${s.ct || s.xy ? ', sideways for warmth or colour' : ''}">
        <div class="pool"></div>
        <span class="bulb">${bulbMarkup(l.icon)}</span>
        <div class="readout"></div>
      </div>
      ${s.xy ? '<div class="satbar" hidden><input type="range" min="0" max="100" aria-label="Saturation"></div>' : ''}
      <div class="details"><div>${lightControlsMarkup(l)}</div></div>`;

    const current = () => state.lights.find(x => x.alias === a);
    refs.pad = makePad($('.pad', el), {
      key: 'L:' + a,
      axis: () => refs.axis,
      toggle: on => { const c = current(); if (c) { c.on = on; touch('pow:' + a); updateCard(c); updateRoom(); } post('power', { alias: a, on }); },
      preview: ({ bri, v, briChanged, xChanged }) => {
        const c = current();
        if (!c) return;
        c.on = true;
        touch('pow:' + a);
        if (briChanged) c.bri = bri;
        if (xChanged && refs.axis?.kind === 'hue') {
          const hs = { h: v, s: hsOf(c).s };
          hsMemo[a] = hs;
          Object.assign(c, { mode: 'rgb', _rgb: hsRgb(hs) });
          touch('col:' + a);
        } else if (xChanged) { c.mode = 'ct'; c.kelvin = v; touch('col:' + a); }
        updateCard(c);
        updateRoom();
      },
      commitBri: value => post('bri', { alias: a, value }),
      commitX: v => refs.axis?.kind === 'hue'
        ? post('colour', { alias: a, value: rgbHex(hsRgb({ h: v, s: hsOf(current()).s })) })
        : post('temp', { alias: a, kelvin: v }),
    });
    const seg = $('.seg', el);
    if (seg) seg.addEventListener('click', e => {
      const b = e.target.closest('[data-mode]'), c = current();
      if (b && c) setMode(c, b.dataset.mode);
    });
    const sat = $('.satbar input', el);
    if (sat) wireSat(sat, {
      set: s => {
        const c = current();
        if (!c) return;
        touch('sat:' + a);
        const hs = { h: hsOf(c).h, s };
        hsMemo[a] = hs;
        Object.assign(c, { on: true, mode: 'rgb', _rgb: hsRgb(hs) });
        touch('col:' + a); touch('pow:' + a);
        updateCard(c);
        updateRoom();
      },
      commit: s => post('colour', { alias: a, value: rgbHex(hsRgb({ h: hsMemo[a]?.h ?? DEFAULT_HS.h, s })) }),
    });
    wireLightControls(el, a);
  }

  fillIcons(el);
  // the details open and close in CSS (.open .details), clipping only while they move
  const chev = $('.chev', el);
  chev.setAttribute('aria-expanded', el.classList.contains('open'));
  chev.addEventListener('click', () => {
    const open = el.classList.toggle('open');
    chev.setAttribute('aria-expanded', open);
    if (open) expanded.add(a); else expanded.delete(a);
  });
  const act = $('[data-act]', el);
  if (act) act.addEventListener('click', () => post(act.dataset.act, { alias: a }));
  wireActions(el, a);
  return { el, refs };
}

// ---------- a light's controls (dropdown in layout 1, settings in layout 2) ----------
function iconRowMarkup(l) {
  const a = l.alias;
  return `<button class="sw-row disclose" data-sw="icon" aria-expanded="${iconOpen.has(a)}" aria-label="Choose icon"><span class="group-label">Icon</span>${ICONS.chev.replace('<svg', '<svg class="go"')}</button>
    ${iconPicker(l.icon, iconOpen.has(a))}`;
}
// colour swatches, effect, icon, Rename/Remove (wire with wireLightControls + wireActions)
function lightControlsMarkup(l) {
  const s = l.supports;
  return `
        ${s.xy ? `<div class="group-label">Colour</div>
          <div class="swatches">${Object.entries(state.colours).map(([n, hex]) =>
              `<button class="swatch" style="--c:${rgbStr(hexRgb(hex))}" title="${cap(n)}" data-colour="${hex}"></button>`).join('')}
            <label class="swatch custom" title="Custom colour"><input type="color" value="#ff8800"></label>
          </div>` : ''}
        ${s.fx ? `<div class="sw-row"><span class="group-label">Effect</span>
            <button class="switch" data-sw="fx" role="switch" aria-checked="false" aria-label="Effect"></button></div>
          <div class="chips hscroll" data-r="effects" hidden>
            ${(l.effects || state.effects).map(e => `<button class="chip" data-effect="${e}">${cap(e)}</button>`).join('')}
          </div>` : ''}
        ${iconRowMarkup(l)}
        <div class="actions">${actionLinks()}</div>`;
}
function wireLightControls(root, a) {
  root.querySelectorAll('[data-colour]').forEach(b => b.addEventListener('click', () => setColour(a, b.dataset.colour)));
  const picker = $('input[type=color]', root);
  if (picker) picker.addEventListener('change', () => setColour(a, picker.value));
  const fxRow = $('[data-r=effects]', root);
  const fxSwitch = $('[data-sw=fx]', root);
  root.querySelectorAll('[data-effect]').forEach(b => b.addEventListener('click', () => {
    touch('fx:' + a);
    root._fx = null;  // re-check against the light once the touch expires
    showEffect(root, a, b.dataset.effect);
    post('effect', { alias: a, name: b.dataset.effect });
  }));
  if (fxSwitch) fxSwitch.addEventListener('click', () => {
    // on: the effect used last (or the first one); off: no effect
    const name = fxSwitch.classList.contains('on') ? 'none' : fxMemo[a] || (state.lights.find(x => x.alias === a)?.effects || state.effects)[0];
    touch('fx:' + a);
    root._fx = null;
    showEffect(root, a, name);
    post('effect', { alias: a, name });
    if (name !== 'none') requestAnimationFrame(() => fxRow.reveal($('.chip.active', fxRow)));
  });
  if (fxRow) makeScroller(fxRow);
}
function updateLightControls(root, l) {
  // only when the effect changed: bringing its chip into view reads layout, which would otherwise force a
  // synchronous layout on every pointer move
  if (!fresh('fx:' + l.alias) && root._fx !== l.effect) {
    root._fx = l.effect;
    showEffect(root, l.alias, l.effect || 'none');
    const row = $('[data-r=effects]', root);
    if (row) requestAnimationFrame(() => row.reveal($('.chip.active', row)));
  }
  const swKey = JSON.stringify([l.on, l.mode, l.xy, l._rgb]);
  if (root._sw !== swKey) { root._sw = swKey; markSwatch(root, l); }
}

// Switch a light between white and colour: white returns to its last white (within its range), colour to
// the colour it showed last (or a warm orange).
function setMode(l, mode) {
  if (lightMode(l) === mode) return;
  if (mode === 'xy') { const hs = hsOf(l); setColour(l.alias, rgbHex(hsRgb(hs)), hs); return; }
  const [lo, hi] = l.range, k = Math.min(hi, Math.max(lo, l.kelvin || 2700));
  Object.assign(l, { on: true, mode: 'ct', kelvin: k });
  touch('col:' + l.alias); touch('pow:' + l.alias);
  updateCard(l);
  updateRoom();
  post('temp', { alias: l.alias, kelvin: k });
}

// Effect switch and chips. The switch is on while an effect runs; its chips show only then.
const fxMemo = {};  // alias -> the effect used last, for switching effects back on
function showEffect(el, alias, name) {
  const on = !!name && name !== 'none';
  if (on) fxMemo[alias] = name;
  const sw = $('[data-sw=fx]', el), row = $('[data-r=effects]', el);
  if (!sw) return;
  sw.classList.toggle('on', on);
  sw.setAttribute('aria-checked', on);
  row.hidden = !on;
  row.querySelectorAll('[data-effect]').forEach(b => b.classList.toggle('active', b.dataset.effect === name));
}

// Presets clamped to a light's (or all lights') range: e.g. Candle becomes 2200K on a light that can't go
// warmer. If two presets clamp to the same value, keep the one whose own value that is (or the first).
// Human wording for connection states (the app retries the unreachable ones on its own)
const STATUS_TEXT = {
  'waiting…': 'Connecting…',
  'connecting…': 'Connecting…',
  'not found': 'Not reachable · retrying',
  'connection failed': 'Connection failed · retrying',
  'connection lost': 'Connection lost · retrying',
  'not paired': 'Not paired',
  'pairing…': 'Pairing…',
  'pairing… not found': 'Pairing · looking for the light…',
};
const statusText = st => STATUS_TEXT[st] || cap(st);

function presetList([lo, hi], marks = []) {
  const list = Object.entries(state.presets).map(([n, k]) => ({ n, k: Math.min(hi, Math.max(lo, k)), exact: k >= lo && k <= hi }));
  const named = list.filter(p => {
    const same = list.filter(q => q.k === p.k);
    return p === (same.find(q => q.exact) || same[0]);
  });
  // marks are unnamed presets (the readout shows only their kelvin)
  return [...named, ...marks.filter(k => !named.some(p => p.k === k)).map(k => ({ k, exact: true }))].sort((a, b) => a.k - b.k);
}
function iconPicker(current, open) {
  // two rows that scroll sideways: light fixtures first, then rooms and things
  return `<div class="icon-section"${open ? '' : ' hidden'}><div class="icon-picker hscroll" style="grid-template-columns: repeat(${Math.ceil(Object.keys(LIGHT_ICONS).length / 2)}, 34px)">${Object.entries(LIGHT_ICONS).map(([n, [label]]) =>
    `<button class="icon-choice${n === (current || 'bulb') ? ' active' : ''}" data-icon-choice="${n}" title="${label}" aria-label="${label}">${iconSvg(n, false)}</button>`).join('')}</div></div>`;
}

function actionLinks() {
  return `<button class="link" data-a="rename">Rename</button>
          <button class="link danger" data-a="remove">Remove</button>`;
}

function wireActions(el, alias) {
  el.querySelectorAll('[data-icon-choice]').forEach(b => b.addEventListener('click', () => {
    const l = state.lights.find(x => x.alias === alias);
    if (l) l.icon = b.dataset.iconChoice;
    post('icon', { alias, icon: b.dataset.iconChoice });
    structure = '';  // rebuild the card with the new icon (it stays expanded, the picker stays open)
    render(state);
  }));
  const iconSw = $('[data-sw=icon]', el), picker = $('.icon-picker', el);
  makeScroller(picker);
  const showChosen = () => requestAnimationFrame(() => picker.reveal($('.icon-choice.active', picker)));
  if (iconOpen.has(alias)) showChosen();  // rebuilt with the picker open (e.g. after choosing): keep the choice in view
  iconSw.addEventListener('click', () => {
    const open = !iconOpen.has(alias);
    if (open) iconOpen.add(alias); else iconOpen.delete(alias);
    iconSw.setAttribute('aria-expanded', open);
    $('.icon-section', el).hidden = !open;
    if (open) showChosen();
    // wait for the popover to grow to the new height, then bring the picker (and the actions below) into view
    if (open) setTimeout(() => $('.actions', el).scrollIntoView({ block: 'nearest', behavior: 'smooth' }), 120);
  });
  el.querySelectorAll('[data-a]').forEach(b => b.addEventListener('click', () => {
    const kind = b.dataset.a;
    if (kind === 'rename') startRename(el, alias);
    if (kind === 'remove') {
      if (b.classList.contains('confirm')) { post('remove', { alias }); return; }
      b.classList.add('confirm'); b.textContent = 'Click to confirm';
      setTimeout(() => { b.classList.remove('confirm'); b.textContent = 'Remove'; }, 3000);
    }
  }));
}

function startRename(el, alias) {
  const name = $('.name', el);
  name.innerHTML = `<input class="rename" value="${esc(alias)}" spellcheck="false">`;
  const input = $('input', name);
  input.focus(); input.select();
  let done = false;
  const finish = save => {
    if (done) return; done = true;
    if (save && input.value.trim() && input.value.trim() !== alias) post('rename', { alias, name: input.value.trim() });
    else { name.textContent = alias; structure = ''; render(state); }
  };
  input.addEventListener('keydown', e => { if (e.key === 'Enter') finish(true); if (e.key === 'Escape') finish(false); });
  input.addEventListener('blur', () => finish(true));
}

// hs: the hue/saturation it was picked as (from the pad or the saturation bar), else taken from the hex
function setColour(alias, hex, hs) {
  const l = state.lights.find(x => x.alias === alias);
  const rgb = hexRgb(hex);
  const { h, s } = hs || rgbHs(rgb);
  hsMemo[alias] = { h, s };
  if (l) { l.on = true; l.mode = 'rgb'; l._rgb = rgb; touch('col:' + alias); touch('pow:' + alias); updateCard(l); updateRoom(); }
  post('colour', { alias, value: hex });
}

// sRGB hex -> CIE xy (same conversion the app uses when sending a colour)
function hexXy(hex) {
  const [r, g, b] = [1, 3, 5].map(i => parseInt(hex.slice(i, i + 2), 16) / 255)
    .map(c => (c > 0.04045 ? ((c + 0.055) / 1.055) ** 2.4 : c / 12.92));
  const X = r * 0.664511 + g * 0.154324 + b * 0.162028;
  const Y = r * 0.283881 + g * 0.668433 + b * 0.047685;
  const Z = r * 0.000088 + g * 0.072310 + b * 0.986039;
  const s = X + Y + Z;
  return s ? [X / s, Y / s] : [0.3227, 0.329];
}
// Ring the swatch whose colour the light is showing (lights shift colours into their gamut a little)
function markSwatch(el, l) {
  const xy = l.mode === 'rgb' && l._rgb ? hexXy(rgbHex(l._rgb)) : l.mode === 'xy' ? l.xy : null;
  el.querySelectorAll('[data-colour]').forEach(b => {
    const [x, y] = hexXy(b.dataset.colour);
    b.classList.toggle('active', !!(l.on && xy && Math.hypot(xy[0] - x, xy[1] - y) < 0.02));
  });
}

function updateCard(l) {
  const card = cards.get(l.alias);
  if (!card || !l.ready || !drawn('#page1')) return;
  const { el, refs } = card;
  const rgb = l.mode === 'rgb' && l._rgb ? l._rgb : lightRgb(l);
  setVar(el, 'c', rgbStr(rgb));
  setVar(el, 'ink', inkFor(rgb));
  el.classList.toggle('on', !!l.on);
  // the pad's x axis follows the mode (white: this light's temperature range; colour: hue)
  const axis = lightAxis(l);
  if (axisKey(axis) !== refs.axisKey) { refs.axis = axis; refs.axisKey = axisKey(axis); refs.pad.setTicks(); }
  else refs.axis = axis;
  const hue = axis?.kind === 'hue';
  refs.pad.sync({ on: !!l.on, bri: l.bri, v: hue ? hsOf(l).h : l.mode === 'ct' ? l.kelvin : null });
  markSeg($('.seg', el), lightMode(l));
  const sat = $('.satbar', el);
  if (sat) {
    sat.hidden = !hue;
    if (hue) showSat(sat, hsOf(l), 'sat:' + l.alias);
  }
  const name = $('.name', el);
  if (!$('input', name)) name.textContent = l.alias;
  // on/off is clear from the orb and white/colour from the switch; the status line only adds what isn't
  // (an effect, reconnecting). While HueBLE re-establishes a dropped connection, the pad dims.
  el.classList.toggle('stale', l.link === false);
  $('.sub', el).textContent = l.link === false ? 'Reconnecting…' : l.on && l.effect && l.effect !== 'none' ? cap(l.effect) : '';
  updateLightControls(el, l);
}

function updateCards() { state.lights.forEach(updateCard); }

// ---------- layout 2: one pad for all lights, in groups ----------
// Every connected light sits on one shared pad. Lights in a group are set together and share an orb (with a
// count); the pad's grid catches the light of every group. Groups are saved (the `groups` action, by light id =
// address) and restored at launch; a light keeps its group while it's disconnected (only connected lights show).
// The very first time (nothing saved), the connected lights start in one group (lights connecting within
// ROOM_JOIN_MS join it too); a light added later gets a group of its own.
//   drag a group        → set it (brightness up/down, warmth or hue sideways), like a card's pad
//   drop it on another  → they become one group; the dropped lights take that group's setting
//   tap a group/light   → select it: its settings open below the pad (tap again to close)
//   hold a group        → its lights fan out around it; drag one out to take it out of the group (or onto
//                         another group to move it there), tap one for its own settings
const ROOM_JOIN_MS = 30000;
const ROOM_FAN = 28;      // px from the group's centre to its fanned-out lights
const ROOM_MERGE = 14;    // px: dropping this close to another group's centre joins it
const ROOM_HOLD = 450;    // ms: a press this long without moving opens a group
let joinFrom = 0;         // when the panel first saw a connected light (the page only hears from the app while open)
let groups = [];          // [{ id, ids: [light id], start }]; ids include lights that aren't connected now
let groupsLoaded = false, firstGrouping = false, savedGroups = '';
let gSeq = 0;
let roomSel = null;       // { g: group id } or { light: light id }
let fanG = null;          // id of the group whose lights are fanned out
let roomView = null;      // 'ct' | 'xy', or null to follow the lights
let roomAxis = null, roomAxisKey = '', roomGrid = { lines: [], sinks: [] };
const roomPad = $('#roomPad'), roomReadout = $('.readout', roomPad), roomAim = $('.aim', roomPad), roomRim = $('.rim', roomPad);
const lightById = id => state.lights.find(l => l.id === id);
const membersOf = g => g.ids.map(lightById).filter(l => l && l.ready);
const groupOf = id => groups.find(g => g.ids.includes(id));
const groupById = id => groups.find(g => g.id === id);

// keep groups in step with the lights: restore the saved ones, drop removed lights, give new ones a group
function syncGroups() {
  if (!groupsLoaded) {
    groupsLoaded = true;
    groups = (state.groups || []).map(ids => ({ id: ++gSeq, ids: ids.slice() }));
    firstGrouping = !groups.length;  // nothing saved yet
    savedGroups = JSON.stringify(groups.map(g => g.ids));
  }
  const known = state.lights.map(l => l.id), ready = state.lights.filter(l => l.ready).map(l => l.id);
  groups.forEach(g => { g.ids = g.ids.filter(id => known.includes(id)); });  // removed lights leave
  groups = groups.filter(g => g.ids.length);
  if (!joinFrom && ready.length) joinFrom = Date.now();
  const early = firstGrouping && Date.now() - joinFrom < ROOM_JOIN_MS;
  ready.filter(id => !groupOf(id)).forEach(id => {
    const start = early && groups.find(g => g.start);
    if (start) start.ids.push(id);
    else groups.push({ id: ++gSeq, ids: [id], start: early && !groups.length });
  });
  const shown = g => !!g && membersOf(g).length > 0;
  if (fanG && !shown(groupById(fanG))) fanG = null;
  if (roomSel?.g && !shown(groupById(roomSel.g))) roomSel = null;
  if (roomSel?.light && !lightById(roomSel.light)?.ready) roomSel = null;
  // remember the grouping (Python saves it, and ignores lights it doesn't know)
  const j = JSON.stringify(whiteGrouping());
  if (j !== savedGroups) { savedGroups = j; post('groups', { groups: whiteGrouping() }); }
}
// groups with a connected light: the ones on the pad
const shownGroups = () => groups.filter(g => membersOf(g).length);

// the lights a group's position stands for, and the ones moving it changes: a light that's off stays off,
// unless the whole group is
const litOrAll = ls => ls.some(l => l.on) ? ls.filter(l => l.on) : ls;
// what a group shows: brightness (average of its lit lights), white or colour, its blended colour
function groupValue(g) {
  const ls = membersOf(g), on = ls.filter(l => l.on), base = litOrAll(ls);
  const bri = Math.round(base.reduce((t, l) => t + (l.bri || 1), 0) / base.length);
  // a light stopped at the end of its range doesn't hold the group back from a light that goes further
  const white = base.filter(l => l.mode === 'ct' && l.kelvin), ks = white.map(l => l.kelvin);
  const warmest = Math.min(...ks), coolest = Math.max(...ks);
  const temps = white.filter(l => !(l.kelvin <= l.range[0] && warmest < l.kelvin) && !(l.kelvin >= l.range[1] && coolest > l.kelvin)).map(l => l.kelvin);
  const k = temps.length ? Math.round(temps.reduce((t, v) => t + v, 0) / temps.length / 50) * 50 : null;
  const col = base.find(l => l.supports.xy && isColour(l));
  const cols = base.map(l => l.mode === 'rgb' && l._rgb ? l._rgb : lightRgb(l));
  const rgb = [0, 1, 2].map(i => Math.round(cols.reduce((t, c) => t + c[i], 0) / cols.length));
  return { ls, on: on.length > 0, bri, k, hs: col ? hsOf(col) : null, colour: !!col && !temps.length, rgb, cols,
           canXY: ls.some(l => l.supports.xy), canCT: ls.some(l => l.supports.ct) };
}
// the view: colour when every lit light that can show colour does (like All Lights), unless chosen
function roomMode() {
  if (roomView) return roomView;
  const able = readyLights().filter(l => l.supports.xy), lit = able.filter(l => l.on);
  const col = lit.length ? lit : able;
  return col.length && col.every(isColour) ? 'xy' : 'ct';
}
// where a group sits on the current axis (fraction), and whether it can move along it
function groupX(v) {
  const a = roomAxis;
  if (!a) return { fx: 0.5, follows: true };
  if (a.kind === 'hue') return v.canXY && v.colour && v.hs ? { fx: v.hs.h / 360, follows: true } : { fx: 0.5, follows: v.canXY };
  return v.k != null ? { fx: clamp01((v.k - a.lo) / (a.hi - a.lo)), follows: true } : { fx: 0.5, follows: v.canCT };
}

// geometry of the room pad (measured; a cached zero size is never kept, as in makePad)
let roomGeo = null;
new ResizeObserver(() => (roomGeo = null)).observe(roomPad);
function roomSize() {
  if (roomGeo) return roomGeo;
  const g = { w: roomPad.offsetWidth, h: roomPad.offsetHeight, R: 11 };
  g.E = g.R + PAD_INSET;
  if (g.w) roomGeo = g;
  return g;
}
const roomPx = (fx, fy) => { const g = roomSize(); return [g.E + fx * (g.w - 2 * g.E), g.E + (1 - fy) * (g.h - 2 * g.E)]; };
const roomFrac = (px, py) => { const g = roomSize(); return [clamp01((px - g.E) / (g.w - 2 * g.E)), clamp01(1 - (py - g.E) / (g.h - 2 * g.E))]; };

// the preset grid for the current axis (as a card's pad), rebuilt when the axis changes
function roomTicks() {
  roomPad.querySelectorAll('.gl, .sink').forEach(t => t.remove());
  const a = roomAxis, presets = a?.presets ?? [];
  roomPad.classList.toggle('hue', a?.kind === 'hue');
  roomPad.style.setProperty('--grad', !a ? 'var(--track), var(--track)' : a.kind === 'hue' ? HUE_GRADIENT : tempGradient([a.lo, a.hi]));
  const ks = presets.map(p => ({ k: p.k, f: (p.k - a.lo) / (a.hi - a.lo) }));
  const cols = a?.kind === 'hue' ? [] : ks.length ? ks : a ? [] : [{ k: '', f: 0.5 }];
  const vs = a ? ks : cols;
  const bs = BRI_PRESETS.map(p => ({ b: p.v, f: (p.v - 1) / 99 }));
  roomPad.insertAdjacentHTML('afterbegin',
    vs.map(c => `<i class="gl v" data-k="${c.k}" style="--f:${c.f}"></i>`).join('')
    + bs.map(r => `<i class="gl h" data-b="${r.b}" style="--f:${r.f}"></i>`).join('')
    + bs.flatMap(r => cols.map(c => `<i class="sink" data-k="${c.k}" data-b="${r.b}" style="--fx:${c.f}; --fy:${r.f}"></i>`)).join(''));
  roomGrid = {
    lines: [...roomPad.querySelectorAll('.gl')].map(el => ({ el, v: el.classList.contains('v'), f: +el.style.getPropertyValue('--f') })),
    sinks: [...roomPad.querySelectorAll('.sink')].map(el => ({ el, fx: +el.style.getPropertyValue('--fx'), fy: +el.style.getPropertyValue('--fy') })),
  };
}
// The grid catches the light of every group: each groove (and sink) takes the light of the source that
// lights it most, centred level with that source and in its colour.
const darkScheme = matchMedia('(prefers-color-scheme: dark)');
darkScheme.addEventListener('change', () => updateRoom());  // the rim's colours are written for one appearance
// the colour a rim (or groove) shows for a light: on a pale pad, a richer version (as --lc / --rc in the CSS)
const rimColour = (c, a) => darkScheme.matches ? `rgb(${c} / ${a})`
  : `oklch(from rgb(${c}) calc(l - 0.1) calc(c * 1.8 + 0.06 * clamp(0, (c - 0.01) / 0.05, 1)) h / ${a})`;
function roomLight(sources) {
  const g = roomSize(), W = g.w - 2 * g.E, H = g.h - 2 * g.E;
  if (W <= 0) return;
  // the rim: each lit group lights the stretch of edge nearest to it (see .pad .rim)
  const rim = sources.filter(s => s.on).map(s => {
    const [px, py] = roomPx(s.fx, s.fy), a = s.lit.toFixed(2);
    return `radial-gradient(circle 130px at ${px.toFixed(1)}px ${py.toFixed(1)}px, ${rimColour(s.c, a)}, `
      + `${rimColour(s.c, (s.lit * 0.45).toFixed(2))} 30%, ${rimColour(s.c, (s.lit * 0.12).toFixed(2))} 65%, transparent)`;
  });
  const rimBg = rim.join(', ') || 'none';
  if (roomRim._bg !== rimBg) { roomRim._bg = rimBg; roomRim.style.background = rimBg; }
  for (const ln of roomGrid.lines) {
    let best = null, bestC = 0;
    for (const s of sources) {
      const d = Math.abs(ln.f - (ln.v ? s.fx : s.fy)) * (ln.v ? W : H);
      const c = s.lit * Math.pow(clamp01(1 - d / LINE_REACH), 1.2);
      if (c > bestC || (!best && s.on)) { best = { s, d }; bestC = c; }
    }
    setVar(ln.el, 'catch', bestC.toFixed(3));
    if (!best) { setVar(ln.el, 'full', 0); continue; }
    const s = best.s;
    setVar(ln.el, 'full', s.on && best.d < 1 ? 1 : 0);
    setVar(ln.el, 'side', ln.v ? (ln.f >= s.fx ? 1 : -1) : (ln.f <= s.fy ? 1 : -1));
    setVar(ln.el, 'c', s.c);
    setVar(ln.el, 'lit', s.lit.toFixed(3));
    const [px, py] = roomPx(s.fx, s.fy);
    setVar(ln.el, ln.v ? 'oy' : 'ox', ln.v ? `${py.toFixed(1)}px` : `${px.toFixed(1)}px`);
  }
  for (const sk of roomGrid.sinks) {
    let best = null, bestC = 0;
    for (const s of sources) {
      const dx = (sk.fx - s.fx) * W, dy = (s.fy - sk.fy) * H, d = Math.hypot(dx, dy);
      const c = s.lit * Math.pow(clamp01(1 - d / 80), 1.6);
      if (c > bestC) { best = { dx, dy, d, s }; bestC = c; }
    }
    setVar(sk.el, 'catch', bestC.toFixed(3));
    if (best) {
      setVar(sk.el, 'c', best.s.c);
      setVar(sk.el, 'sx', best.d ? (best.dx / best.d).toFixed(2) : 0);
      setVar(sk.el, 'sy', best.d ? (best.dy / best.d).toFixed(2) : 0);
    }
  }
}

// ---------- room state → pad ----------
let roomDrag = null;      // the gesture in progress
const roomShown = {};     // group id → { fx, fy } shown while dragging (unrounded, follows the pointer)
function srcMarkup(g) {
  const ls = membersOf(g), first = ls[0];
  return `<div class="src" data-g="${g.id}"><div class="pool"></div><span class="bulb">${bulbMarkup(ls.length > 1 ? 'bulb' : first?.icon)}</span>`
    + (ls.length > 1 ? `<i class="count">${ls.length}</i><i class="ring"></i>` : '')
    + (ls.length > 1 ? ls.map(l => `<span class="mem" data-id="${esc(l.id)}" title="${esc(l.alias)}"><span class="bulb">${bulbMarkup(l.icon)}</span></span>`).join('') : '')
    + '</div>';
}
// No light connected (yet): say what's going on and what to do, instead of an empty pad
let roomEmptyKey = '';
function roomEmpty(show) {
  const box = $('#roomEmpty');
  box.hidden = !show;
  if (!show) { roomEmptyKey = ''; return; }
  const all = state.lights, by = re => all.filter(l => re.test(l.status));
  const connecting = by(/^(waiting|connecting)/), unreachable = by(/^(not found|connection failed|connection lost)$/);
  const unpaired = by(/^(not paired|pairing)/);
  const icon = name => `<span class="bulb">${iconSvg(name, false)}</span>`;
  let kind, html;
  if (!all.length) {
    kind = 'none';
    html = `${icon('bulb')}<b>No lights yet</b><div class="hint">Press <i>Add Light</i> below to find your Hue lights nearby.</div>`;
  } else if (connecting.length) {
    const n = all.length;
    kind = 'connecting' + connecting.length;
    html = `<div class="spinner"></div><b>Connecting to your ${n === 1 ? 'light' : `${n} lights`}…</b>
      <div class="hint">${n - connecting.length ? `${n - connecting.length} of ${n} done. ` : ''}This takes a few seconds.</div>`;
  } else if (unreachable.length) {
    kind = 'unreachable';
    html = `${icon('bulb')}<b>Can't reach your ${unreachable.length === 1 ? 'light' : 'lights'}</b>
      <div class="hint">Make sure ${unreachable.length === 1 ? 'it is' : 'they are'} switched on and within Bluetooth range. Trying again every 20 seconds.</div>
      <button class="btn ghost" data-retry>Try again now</button>`;
  } else {
    kind = 'unpaired';
    html = `${icon('bulb')}<b>${unpaired.length === 1 ? 'Your light isn\'t' : 'Your lights aren\'t'} paired yet</b>
      <div class="hint">Pair ${unpaired.length === 1 ? 'it' : 'them'} on ${unpaired.length === 1 ? 'its card' : 'their cards'} first.</div>
      <button class="btn" data-cards>Show the cards</button>`;
  }
  if (kind === roomEmptyKey) return;
  roomEmptyKey = kind;
  box.innerHTML = html;
  $('[data-retry]', box)?.addEventListener('click', () => {
    unreachable.forEach(l => { l.status = 'connecting…'; post('reconnect', { alias: l.alias }); });
    roomEmpty(true);
  });
  $('[data-cards]', box)?.addEventListener('click', () => pager.show(1));
}

let roomStructure = '';
function updateRoom() {
  syncGroups();  // always: groups follow lights connecting, leaving and being removed, and are saved
  if (!drawn('#page2')) return;  // see `peeking`
  const ready = readyLights();
  $('#room').hidden = !ready.length;
  roomEmpty(!ready.length);
  if (!ready.length) return;

  // White / Colour, when some lights can show colour and some white
  const canSwitch = ready.some(l => l.supports.xy) && ready.some(l => l.supports.ct);
  const mode = canSwitch ? roomMode() : ready.some(l => l.supports.ct) ? 'ct' : 'xy';
  $('#roomSeg').hidden = !canSwitch;
  markSeg($('#roomSeg'), mode);
  colourSplit(canSwitch && mode === 'xy');
  const axis = mode === 'xy' && ready.some(l => l.supports.xy) ? hueAxis() : ready.some(l => l.supports.ct) ? ctAxis(state.tempRange, ready.filter(l => l.supports.ct).flatMap(l => l.range)) : null;
  roomAxis = axis;
  if (axisKey(axis) !== roomAxisKey) { roomAxisKey = axisKey(axis); roomTicks(); }

  // one light source per group (rebuilt when groups, their lights or icons change)
  const sig = JSON.stringify(shownGroups().map(g => [g.id, membersOf(g).map(l => [l.id, l.icon])]));
  if (sig !== roomStructure) {
    roomStructure = sig;
    roomPad.querySelectorAll('.src').forEach(e => e.remove());
    roomPad.insertAdjacentHTML('beforeend', shownGroups().map(srcMarkup).join(''));
  }
  const sources = [];
  const lit = ready.filter(l => l.on);
  shownGroups().forEach(g => {
    const el = roomPad.querySelector(`.src[data-g="${g.id}"]`);
    if (!el) return;
    const v = groupValue(g), { fx, follows } = groupX(v), shown = roomShown[g.id];
    const x = shown?.fx ?? fx, y = shown?.fy ?? (v.bri - 1) / 99;
    setVar(el, 'x', x); setVar(el, 'y', y);
    setVar(el, 'c', rgbStr(v.rgb));
    setVar(el, 'ink', inkFor(v.rgb));
    setVar(el, 'bri', v.on ? v.bri / 100 : 0);
    setVar(el, 'bulbbg', v.cols.length > 1 ? `linear-gradient(135deg, ${v.cols.map(c => `rgb(${rgbStr(c)})`).join(', ')})` : `rgb(${rgbStr(v.rgb)})`);
    el.classList.toggle('on', v.on);
    // the colour view shows only lights that can make coloured light
    const away = axis?.kind === 'hue' && !v.canXY;
    el.classList.toggle('away', away);
    el.classList.toggle('faded', !follows && !away);
    el.classList.toggle('sel', roomSel?.g === g.id || (!!roomSel?.light && g.ids.includes(roomSel.light) && g.ids.length === 1));
    el.classList.toggle('open', fanG === g.id);
    el.querySelector('.bulb').title = v.ls.map(l => l.alias).join(', ');
    // fanned-out lights: evenly around the group. Near an edge the whole ring shifts into the pad (rather
    // than squashing lights onto the group, where a tap would hit them instead of the group).
    const n = v.ls.length;
    if (n > 1) v.ls.forEach((l, i) => {
      const m = el.querySelector(`.mem[data-id="${CSS.escape(l.id)}"]`);
      if (!m) return;
      const dragged = roomDrag?.mode === 'member' && roomDrag.id === l.id && roomDrag.moved;
      if (!dragged) {
        const ang = -Math.PI / 2 + i * 2 * Math.PI / n, [cx, cy] = roomPx(x, y), sz = roomSize(), room = ROOM_FAN + 12;
        const rx = Math.min(sz.w - room, Math.max(room, cx)), ry = Math.min(sz.h - room, Math.max(room, cy));
        const mx = rx + ROOM_FAN * Math.cos(ang) - cx, my = ry + ROOM_FAN * Math.sin(ang) - cy;
        setVar(m, 'mx', `${mx.toFixed(1)}px`); setVar(m, 'my', `${my.toFixed(1)}px`);
      }
      const rgb = l.mode === 'rgb' && l._rgb ? l._rgb : lightRgb(l);
      setVar(m, 'c', rgbStr(rgb)); setVar(m, 'ink', inkFor(rgb));
      m.classList.toggle('on', !!l.on);
    });
    if (!away) sources.push({ fx: x, fy: y, on: v.on, lit: v.on ? 0.3 + 0.7 * v.bri / 100 : 0, c: rgbStr(v.rgb) });
  });
  roomLight(sources);

  // the card: summary and the average colour (for its glass controls)
  const cols = (lit.length ? lit : ready).map(l => l.mode === 'rgb' && l._rgb ? l._rgb : lightRgb(l));
  const avg = [0, 1, 2].map(i => Math.round(cols.reduce((t, c) => t + c[i], 0) / cols.length));
  const room = $('#room');
  setVar(room, 'c', rgbStr(avg)); setVar(room, 'ink', inkFor(avg));
  room.classList.toggle('on', lit.length > 0);
  $('#roomSum').textContent = [shownGroups().length > 1 ? `${shownGroups().length} groups` : '', lit.length && lit.length < ready.length ? `${lit.length} of ${ready.length} on` : ''].filter(Boolean).join(' · ');

  // saturation of the selected group, in the colour view
  if (axis?.kind === 'hue' && roomSel) {
    const g = roomSel.g ? groupById(roomSel.g) : groupOf(roomSel.light);
    if (g && !groupValue(g).canXY) roomSel = null;
  }
  if (fanG && roomPad.querySelector(`.src[data-g="${fanG}"].away`)) fanG = null;
  const selG = roomSelGroup(), sv = selG && groupValue(selG);
  const showSatbar = axis?.kind === 'hue' && !!sv && sv.canXY && sv.colour;
  $('#roomSat').hidden = !showSatbar;
  if (showSatbar) showSat($('#roomSat'), sv.hs || DEFAULT_HS, 'sat:room');
  updateRoomSettings();
}
// the group a selection belongs to (a selected single light: its group if it's alone in it)
function roomSelGroup() {
  if (roomSel?.g) return groupById(roomSel.g);
  if (roomSel?.light) { const g = groupOf(roomSel.light); return g && g.ids.length === 1 ? g : null; }
  return null;
}

// In the colour view, a group mixing colour lights with white-only ones splits: its colour lights become a
// group of their own (`from`: where they came from), so they can be coloured while the others are hidden.
// Back in white, they rejoin that group and take its setting. Only the white grouping is saved.
let inColour = false;
function colourSplit(colour) {
  if (colour === inColour) return;
  inColour = colour;
  if (colour) {
    shownGroups().forEach(g => {
      const able = membersOf(g).filter(l => l.supports.xy).map(l => l.id);
      if (!able.length || able.length === membersOf(g).length) return;  // all colour, or none: nothing to split
      g.ids = g.ids.filter(id => !able.includes(id));
      groups.push({ id: ++gSeq, ids: able, from: g.id });
      if (fanG === g.id) fanG = null;
    });
  } else {
    groups.filter(g => g.from).forEach(g => {
      const home = groupById(g.from);
      if (home) joinGroup(home, g.ids.slice());
      else delete g.from;  // its group is gone (e.g. all its lights removed): it stays a group of its own
    });
  }
}
// the grouping to save: split-off colour lights counted back in their group
function whiteGrouping() {
  return groups.filter(g => !(g.from && groupById(g.from)))
    .map(g => [...g.ids, ...groups.filter(x => x.from === g.id).flatMap(x => x.ids)]);
}

// ---------- setting groups ----------
// Apply a value to lights locally (the cards follow) and send it; bri: %, k: kelvin, hs: colour, on: power
function setLights(ls, { bri, k, hs, on }, send = true) {
  ls.forEach(l => {
    const a = l.alias;
    if (on === false) { l.on = false; touch('pow:' + a); if (send) post('power', { alias: a, on: false }); return; }
    l.on = true; touch('pow:' + a);
    if (bri != null) { l.bri = bri; touch('bri:' + a); if (send) post('bri', { alias: a, value: bri }); }
    if (k != null && l.supports.ct) {
      const [lo, hi] = l.range, kk = Math.min(hi, Math.max(lo, k));
      Object.assign(l, { mode: 'ct', kelvin: kk }); touch('col:' + a);
      if (send) post('temp', { alias: a, kelvin: kk });
    }
    if (hs && l.supports.xy) {
      hsMemo[a] = { h: hs.h, s: hs.s };
      Object.assign(l, { mode: 'rgb', _rgb: hsRgb(hs) }); touch('col:' + a);
      if (send) post('colour', { alias: a, value: rgbHex(hsRgb(hs)) });
    }
    if (on === true && bri == null && k == null && !hs && send) post('power', { alias: a, on: true });
    updateCard(l);
    // its card's pad follows (as the All Lights pad moves them); a hidden card catches up when shown
    if (drawn('#page1')) cards.get(a)?.refs.pad?.force({ bri: bri ?? undefined, v: k != null && l.mode === 'ct' ? l.kelvin : hs && l.supports.xy ? hs.h : undefined });
  });
}
// a group's current setting, to give to lights joining it
function settingOf(g) {
  const v = groupValue(g);
  if (!v.on) return { on: false };
  // white: its temperature; a group of white-only bulbs has none, so lights joining it go warm white like them
  return { bri: v.bri, k: v.colour ? null : v.k ?? 2700, hs: v.colour ? v.hs : null };
}
// move lights into a group: they take its setting
function joinGroup(target, ids) {
  const moving = ids.map(lightById).filter(Boolean);
  const s = settingOf(target);  // the group's setting before they join (not blended with theirs)
  groups.forEach(g => { if (g !== target) g.ids = g.ids.filter(id => !ids.includes(id)); });
  target.ids.push(...ids.filter(id => !target.ids.includes(id)));
  groups = groups.filter(g => g.ids.length);
  if (s.on === false) setLights(moving, { on: false });
  else setLights(litOrAll(moving), s);
}

// ---------- gestures on the room pad ----------
const nearestSrc = (px, py, skip) => {
  let best = null, bestD = Infinity;
  roomPad.querySelectorAll('.src:not(.away)').forEach(el => {
    if (el.dataset.g === String(skip)) return;
    const [cx, cy] = roomPx(+el._x, +el._y);
    const d = Math.hypot(px - cx, py - cy);
    if (d < bestD) { best = el; bestD = d; }
  });
  return best && { el: best, d: bestD, g: groupById(+best.dataset.g) };
};
const padPoint = e => { const r = roomPad.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
// what's under the pointer: a fanned-out light, then the topmost group orb
function roomHit(px, py) {
  const R = roomSize().R;
  if (fanG) {
    const el = roomPad.querySelector(`.src[data-g="${fanG}"]`);
    for (const m of el ? el.querySelectorAll('.mem') : []) {
      const [cx, cy] = roomPx(+el._x, +el._y);
      if (Math.hypot(px - (cx + parseFloat(m._mx)), py - (cy + parseFloat(m._my))) <= 11) return { mem: m.dataset.id, g: +el.dataset.g };
    }
  }
  const srcs = [...roomPad.querySelectorAll('.src:not(.away)')].reverse();
  for (const el of srcs) {
    const [cx, cy] = roomPx(+el._x, +el._y);
    if (Math.hypot(px - cx, py - cy) <= R) return { g: +el.dataset.g };
  }
  return null;
}
// Hovering an empty spot: the nearest group lifts a little, a ring in its colour shows where a tap would put
// it, and the grooves (and sink) it would snap to light up, as on a card's pad. null clears it all.
function roomAiming(at) {
  roomPad.querySelectorAll('.src.next, .gl.hover, .sink.hover').forEach(x => x.classList.remove('next', 'hover'));
  const t = at && nearestSrc(at[0], at[1]);
  if (!t) { roomPad.classList.remove('aiming'); return; }
  t.el.classList.add('next');
  roomPad.classList.toggle('single', roomPad.querySelectorAll('.src:not(.away)').length === 1);
  const [fx, fy] = roomFrac(at[0], at[1]), s = roomSnap(fx, fy, 5, litOrAll(membersOf(t.g)));
  setVar(roomAim, 'c', t.el._c);
  setVar(roomPad, 'ax', s.x); setVar(roomPad, 'ay', s.y);
  // a dashed line from the light to the ring, between their edges
  const [ox, oy] = roomPx(+t.el._x, +t.el._y), [ax, ay] = roomPx(s.x, s.y), d = Math.hypot(ax - ox, ay - oy);
  const from = roomSize().R + 5, to = d - 9, ang = Math.atan2(ay - oy, ax - ox);
  const tether = $('.tether', roomPad);
  setVar(tether, 'c', t.el._c);
  setVar(tether, 'tx', `${(ox + Math.cos(ang) * from).toFixed(1)}px`);
  setVar(tether, 'ty', `${(oy + Math.sin(ang) * from).toFixed(1)}px`);
  setVar(tether, 'tw', `${Math.max(0, to - from).toFixed(1)}px`);
  setVar(tether, 'ta', `${ang.toFixed(3)}rad`);
  roomPad.classList.add('aiming');
  if (s.near) roomPad.querySelectorAll(`.gl.v[data-k="${s.near.k}"]`).forEach(g => g.classList.add('hover'));
  if (s.nb) {
    roomPad.querySelectorAll(`.gl.h[data-b="${s.nb.v}"]`).forEach(g => g.classList.add('hover'));
    roomPad.querySelectorAll(`.sink[data-b="${s.nb.v}"]`).forEach(sk => {
      if (!roomAxis || (s.near && +sk.dataset.k === s.near.k)) sk.classList.add('hover');
    });
  }
}

// pointer position → snapped value on the current axis and brightness (as a card's pad snaps);
// ls: the lights being placed, which stop at the furthest any of them goes
function roomSnap(fx, fy, tolPx, ls) {
  const sz = roomSize(), a = roomAxis;
  const tb = tolPx / Math.max(1, sz.h - 2 * sz.E) * 99;
  const nb = nearBri(1 + fy * 99, tb);
  const bri = nb ? nb.v : Math.round(1 + fy * 99), y = nb ? (nb.v - 1) / 99 : fy;
  let v = null, x = fx, near = null;
  if (a) {
    const tv = tolPx / Math.max(1, sz.w - 2 * sz.E) * (a.hi - a.lo), raw = a.lo + fx * (a.hi - a.lo);
    near = a.presets.find(p => Math.abs(p.k - raw) <= tv);
    v = near ? near.k : Math.round(raw / a.step) * a.step;
    x = near ? (near.k - a.lo) / (a.hi - a.lo) : fx;
    const ranges = a.kind === 'ct' ? ls.filter(l => l.supports.ct).map(l => l.range) : [];
    if (ranges.length) {
      const lo = Math.min(...ranges.map(r => r[0])), hi = Math.max(...ranges.map(r => r[1]));
      if (v < lo || v > hi) { v = Math.min(hi, Math.max(lo, v)); near = null; x = (v - a.lo) / (a.hi - a.lo); }
    }
  } else x = 0.5;
  return { bri, v, x, y, nb, near };
}
function roomReveal(bri, v) {
  const a = roomAxis, bname = BRI_PRESETS.find(p => p.v === bri)?.n;
  let x = '';
  if (v != null && a?.kind === 'hue') x = `<span class="sep"></span>${cap(a.presets.find(p => p.k === v)?.n || hueName(v))}`;
  else if (v != null && a) { const n = a.presets.find(p => p.k === v)?.n; x = `<span class="sep"></span>${v}<small>K</small>${n ? `<em>${cap(n)}</em>` : ''}`; }
  roomReadout.innerHTML = `${bri}<small>%</small>` + (bname ? `<em>${cap(bname)}</em>` : '') + x;
  roomReadout.classList.add('show');
  clearTimeout(roomReveal.t);
}
const roomHideSoon = () => { clearTimeout(roomReveal.t); roomReveal.t = setTimeout(() => roomReadout.classList.remove('show'), 1400); };
let roomFrame = 0, roomPend = null;
function roomSend() {
  if (!roomPend) return;
  const { g, bri, v, xChanged, yChanged } = roomPend;
  roomPend = null;
  setLights(litOrAll(membersOf(g)), {
    bri: yChanged ? bri : null,
    k: xChanged && roomAxis?.kind === 'ct' ? v : null,
    hs: xChanged && roomAxis?.kind === 'hue' ? { h: v, s: (groupValue(g).hs || DEFAULT_HS).s } : null,
  });
}

roomPad.addEventListener('pointerdown', e => {
  if (e.button !== 0) return;
  const [px, py] = padPoint(e), hit = roomHit(px, py);
  roomDrag = { x0: px, y0: py, moved: false, axX: false, axY: false, hit };
  if (hit?.mem) { roomDrag.mode = 'member'; roomDrag.id = hit.mem; roomDrag.g = hit.g; }
  else if (hit) {
    roomDrag.mode = 'group'; roomDrag.g = hit.g;
    const el = roomPad.querySelector(`.src[data-g="${hit.g}"]`);
    el.classList.add('press');
    const [cx, cy] = roomPx(+el._x, +el._y);
    roomDrag.gx = px - cx; roomDrag.gy = py - cy;  // keep the grab offset
    roomDrag.v0 = groupValue(groupById(hit.g));
    // hold a group to fan its lights out
    if (groupById(hit.g).ids.length > 1) roomDrag.hold = setTimeout(() => {
      if (!roomDrag || roomDrag.moved) return;
      fanG = hit.g; roomDrag.mode = 'fan'; post('haptic');
      el.classList.remove('press');
      updateRoom();
    }, ROOM_HOLD);
  } else roomDrag.mode = 'pad';
  roomPad.setPointerCapture(e.pointerId);
});
roomPad.addEventListener('pointermove', e => {
  const [px, py] = padPoint(e);
  if (!roomDrag) {  // hovering: the orb (or fanned light) under the pointer responds; elsewhere the aim ring
    const hit = roomHit(px, py);
    roomPad.querySelectorAll('.src.hover, .mem.hover').forEach(x => x.classList.remove('hover'));
    if (hit?.mem) roomPad.querySelector(`.mem[data-id="${CSS.escape(hit.mem)}"]`)?.classList.add('hover');
    else if (hit) roomPad.querySelector(`.src[data-g="${hit.g}"]`)?.classList.add('hover');
    roomAiming(hit || fanG ? null : [px, py]);
    return;
  }
  const d = roomDrag, dx = px - d.x0, dy = py - d.y0;
  if (!d.moved && Math.hypot(dx, dy) < 4) return;
  if (!d.moved) {
    d.moved = true; clearTimeout(d.hold);
    roomPad.classList.remove('aiming');
    roomPad.querySelectorAll('.src.press').forEach(x => x.classList.remove('press'));
  }
  if (d.mode === 'fan' && Math.hypot(dx, dy) > 12) {
    // still holding after the fan opened: pick up the light nearest the direction of travel
    const el = roomPad.querySelector(`.src[data-g="${d.g}"]`);
    let best = null, bestD = Infinity;
    el.querySelectorAll('.mem').forEach(m => {
      const dd = Math.hypot(dx - parseFloat(m._mx), dy - parseFloat(m._my));
      if (dd < bestD) { best = m; bestD = dd; }
    });
    if (best) { d.mode = 'member'; d.id = best.dataset.id; }
  }
  if (d.mode === 'member') {
    const el = roomPad.querySelector(`.src[data-g="${d.g}"]`), m = el?.querySelector(`.mem[data-id="${CSS.escape(d.id)}"]`);
    if (!m) return;
    const [cx, cy] = roomPx(+el._x, +el._y);
    m.classList.add('dragging');
    setVar(m, 'mx', `${(px - cx).toFixed(1)}px`); setVar(m, 'my', `${(py - cy).toFixed(1)}px`);
    const t = nearestSrc(px, py, d.g);
    roomPad.querySelectorAll('.src.target').forEach(x => x.classList.toggle('target', x === t?.el && t.d <= ROOM_MERGE));
    if (t && t.d <= ROOM_MERGE) t.el.classList.add('target');
    return;
  }
  if (d.mode !== 'group') return;
  // dragging a group: axis-aware like a card's pad
  if (Math.abs(dx) > 8 && roomAxis && roomPad.querySelector(`.src[data-g="${d.g}"]:not(.faded)`)) d.axX = true;
  if (Math.abs(dy) > 5) d.axY = true;
  if (!d.axX && !d.axY) return;
  const g = groupById(d.g), el = roomPad.querySelector(`.src[data-g="${d.g}"]`);
  el.classList.add('dragging'); roomPad.classList.add('moving');
  const [fx, fy] = roomFrac(px - d.gx, py - d.gy), moved = litOrAll(membersOf(g)), s = roomSnap(fx, fy, 4, moved);
  if ((s.nb && s.nb.v !== d.snapB) || (s.near && s.near.k !== d.snapV)) post('haptic');
  d.snapB = s.nb?.v; d.snapV = s.near?.k;
  const v0 = d.v0, x0 = groupX(v0).fx;
  roomShown[d.g] = { fx: d.axX ? s.x : x0, fy: d.axY ? s.y : (v0.bri - 1) / 99 };
  const bri = d.axY ? s.bri : v0.bri;
  const v = d.axX ? s.v : null;
  // merging? (by the pointer, not the snapped spot)
  const t = nearestSrc(px - d.gx, py - d.gy, d.g);
  roomPad.querySelectorAll('.src.target').forEach(x => x.classList.remove('target'));
  d.target = t && t.d <= ROOM_MERGE ? t.g.id : null;
  if (d.target) t.el.classList.add('target');
  roomReveal(bri, v ?? (roomAxis?.kind === 'hue' ? v0.hs?.h ?? null : v0.k));
  roomPend = { g, bri, v, xChanged: d.axX, yChanged: d.axY };
  // show it at once; send at most once a frame
  setLights(moved, { bri: d.axY ? bri : null,
    k: d.axX && roomAxis?.kind === 'ct' ? v : null,
    hs: d.axX && roomAxis?.kind === 'hue' ? { h: v, s: (v0.hs || DEFAULT_HS).s } : null }, false);
  updateRoom();
  if (!roomFrame) roomFrame = requestAnimationFrame(() => { roomFrame = 0; roomSend(); });
});
function roomEnd(e, cancelled) {
  const d = roomDrag;
  roomDrag = null;
  if (!d) return;
  clearTimeout(d.hold);
  if (roomFrame) { cancelAnimationFrame(roomFrame); roomFrame = 0; }
  roomPad.classList.remove('moving');
  roomPad.querySelectorAll('.src.press, .src.dragging, .mem.dragging, .src.target').forEach(x => x.classList.remove('press', 'dragging', 'target'));
  const [px, py] = e ? padPoint(e) : [d.x0, d.y0];
  if (cancelled) { delete roomShown[d.g]; roomPend = null; updateRoom(); return; }
  if (d.mode === 'member') {
    if (!d.moved) { roomSel = { light: d.id }; updateRoom(); return; }  // tap a fanned-out light: its settings
    const from = groupById(d.g), t = nearestSrc(px, py, d.g);
    if (t && t.d <= ROOM_MERGE) joinGroup(t.g, [d.id]);  // onto another group: it joins that one
    else {
      const el = roomPad.querySelector(`.src[data-g="${d.g}"]`), [cx, cy] = roomPx(+el._x, +el._y);
      if (Math.hypot(px - cx, py - cy) > ROOM_FAN * 0.6) {
        // out of the group: a group of its own, set to where it was dropped
        from.ids = from.ids.filter(id => id !== d.id);
        const ng = { id: ++gSeq, ids: [d.id] };
        groups.push(ng);
        const [fx, fy] = roomFrac(px, py), s = roomSnap(fx, fy, 5, [lightById(d.id)]);
        setLights([lightById(d.id)], { bri: s.bri, k: roomAxis?.kind === 'ct' ? s.v : null,
          hs: roomAxis?.kind === 'hue' && lightById(d.id).supports.xy ? { h: s.v, s: DEFAULT_HS.s } : null });
        roomSel = { g: ng.id };
        if (from.ids.length < 2) fanG = null;
      }
    }
    groups = groups.filter(g => g.ids.length);
    updateRoom();
    return;
  }
  if (d.mode === 'fan') { updateRoom(); return; }  // released after the fan opened: it stays open
  if (d.mode === 'group') {
    if (!d.moved) {  // tap: select (or deselect) the group; closes an open fan
      fanG = null;
      roomSel = roomSel?.g === d.g ? null : { g: d.g };
      updateRoom();
      return;
    }
    if (roomPend) roomSend();
    fanG = null;  // moved: its lights fold back in
    if (d.target) { const g = groupById(d.g); joinGroup(groupById(d.target), g.ids.slice()); roomSel = { g: d.target }; }
    delete roomShown[d.g];
    roomHideSoon();
    updateRoom();
    roomFlash(d.target ?? d.g);
    return;
  }
  // a tap on the pad: closes an open fan, or the nearest group jumps there
  if (!d.moved) {
    if (fanG) { fanG = null; updateRoom(); return; }
    const g = nearestSrc(px, py)?.g;
    if (!g) return;
    const moved = litOrAll(membersOf(g)), [fx, fy] = roomFrac(px, py), s = roomSnap(fx, fy, 5, moved), v = groupValue(g);
    setLights(moved, { bri: s.bri,
      k: roomAxis?.kind === 'ct' && v.canCT ? s.v : null,
      hs: roomAxis?.kind === 'hue' && v.canXY ? { h: s.v, s: (v.hs || DEFAULT_HS).s } : null });
    roomReveal(s.bri, s.v); roomHideSoon();
    roomAiming(null);
    updateRoom();
    roomFlash(g.id);
  }
}
function roomFlash(id) {  // a short flash on release, as on a card's pad
  const el = roomPad.querySelector(`.src[data-g="${id}"]`);
  if (!el) return;
  el.classList.remove('flash'); void el.offsetWidth; el.classList.add('flash');
  setTimeout(() => el.classList.remove('flash'), 750);
}
roomPad.addEventListener('pointerup', e => roomEnd(e, false));
roomPad.addEventListener('pointercancel', () => roomEnd(null, true));
roomPad.addEventListener('pointerleave', () => {
  roomAiming(null);
  roomPad.querySelectorAll('.src.hover, .mem.hover').forEach(x => x.classList.remove('hover'));
});
// keyboard, as on a card's pad: ↑/↓ brightness, ←/→ warmth or hue (Shift: bigger steps), Space on/off —
// for the selected group (or the only one)
roomPad.addEventListener('keydown', e => {
  if (e.key === 'Escape' && (fanG || roomSel)) { e.stopPropagation(); fanG = null; roomSel = null; updateRoom(); return; }
  if (e.target !== roomPad) return;
  const shown = shownGroups().filter(g => !roomPad.querySelector(`.src[data-g="${g.id}"].away`));
  const g = roomSelGroup() || (shown.length === 1 ? shown[0] : null);
  if (!g) return;
  const v = groupValue(g), a = roomAxis, step = e.shiftKey ? 10 : 1;
  if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); setLights(membersOf(g), v.on ? { on: false } : { on: true }); updateRoom(); return; }
  let bri = null, x = null;
  if (e.key === 'ArrowUp') bri = Math.min(100, v.bri + step);
  if (e.key === 'ArrowDown') bri = Math.max(1, v.bri - step);
  if ((e.key === 'ArrowRight' || e.key === 'ArrowLeft') && a) {
    const cur = a.kind === 'hue' ? (v.hs?.h ?? 0) : (v.k ?? Math.round((a.lo + a.hi) / 2 / 50) * 50);
    x = Math.min(a.hi, Math.max(a.lo, cur + (e.key === 'ArrowRight' ? 1 : -1) * a.key * step));
  }
  if (bri == null && x == null) return;
  e.preventDefault();
  setLights(litOrAll(membersOf(g)), { bri, k: x != null && a.kind === 'ct' ? x : null, hs: x != null && a.kind === 'hue' ? { h: x, s: (v.hs || DEFAULT_HS).s } : null });
  roomReveal(bri ?? v.bri, x ?? (a?.kind === 'hue' ? v.hs?.h : v.k)); roomHideSoon();
  updateRoom();
  roomFlash(g.id);
});
$('#roomSeg').addEventListener('click', e => {
  const b = e.target.closest('[data-mode]');
  if (!b) return;
  roomView = b.dataset.mode;
  updateRoom();
});
wireSat($('#roomSat input'), {
  set: s => {
    const g = roomSelGroup();
    if (!g) return;
    touch('sat:room');
    setLights(membersOf(g), { hs: { h: (groupValue(g).hs || DEFAULT_HS).h, s } }, false);
    updateRoom();
  },
  commit: s => {
    const g = roomSelGroup();
    if (g) setLights(membersOf(g), { hs: { h: (groupValue(g).hs || DEFAULT_HS).h, s } });
  },
});

// ---------- settings of the selected group or light, below the pad ----------
let roomSettingsKey = '';
function updateRoomSettings() {
  const box = $('#roomSettings');
  const g = roomSel?.g ? groupById(roomSel.g) : null;
  const l = roomSel?.light ? lightById(roomSel.light) : g && g.ids.length === 1 ? lightById(g.ids[0]) : null;
  const key = JSON.stringify(l ? ['l', l.id, l.alias, l.icon, l.supports, l.effects, groupOf(l.id)?.ids.length]
                               : g ? ['g', g.id, membersOf(g).map(m => [m.id, m.alias, m.icon])] : null);
  if (key !== roomSettingsKey) {
    roomSettingsKey = key;
    box.innerHTML = '';
    box._fx = undefined; box._sw = undefined;
    if (l) {
      const inGroup = (groupOf(l.id)?.ids.length || 0) > 1;
      box.innerHTML = `<div class="rs-head">
          ${inGroup ? `<button class="rs-back" data-back aria-label="Back to the group">‹ Group</button>` : ''}
          <div class="title"><span class="name">${esc(l.alias)}</span><span class="sub"></span></div>
          ${inGroup ? '' : '<button class="switch" data-sw="power" role="switch" aria-label="Power"></button>'}
        </div>${lightControlsMarkup(l)}`;
      wireLightControls(box, l.alias);
      wireActions(box, l.alias);
    } else if (g) {
      const ls = membersOf(g);
      box.innerHTML = `<div class="rs-head">
          <div class="title"><span class="name">Group</span><span class="sub">${ls.length} lights</span></div>
          <button class="switch" data-sw="power" role="switch" aria-label="Power"></button>
        </div>
        <div class="rs-members">${ls.map(m => `<div class="rs-member" data-id="${esc(m.id)}">
            <button class="bulb" data-power aria-label="Turn ${esc(m.alias)} on or off">${bulbMarkup(m.icon)}</button>
            <button class="rs-open"><span class="name">${esc(m.alias)}</span><span class="sub"></span>${ICONS.chev.replace('<svg', '<svg class="go"')}</button></div>`).join('')}</div>
        ${ls.every(m => m.supports.xy) ? `<div class="group-label">Colour</div>
          <div class="swatches">${Object.entries(state.colours).map(([n, hex]) =>
            `<button class="swatch" style="--c:${rgbStr(hexRgb(hex))}" title="${cap(n)}" data-colour="${hex}"></button>`).join('')}</div>` : ''}
        <div class="hint">Hold the group's light to take one out.</div>`;
      box.querySelectorAll('.rs-member').forEach(row => {
        $('.rs-open', row).addEventListener('click', () => { roomSel = { light: row.dataset.id }; updateRoom(); });
        $('[data-power]', row).addEventListener('click', () => {  // the icon turns the light on or off
          const m = lightById(row.dataset.id);
          if (m) { setLights([m], { on: !m.on }); updateRoom(); }
        });
      });
      box.querySelectorAll('[data-colour]').forEach(b => b.addEventListener('click', () => {
        const hs = rgbHs(hexRgb(b.dataset.colour));
        setLights(membersOf(groupById(roomSel.g)), { hs });
        updateRoom();
      }));
    }
    $('[data-back]', box)?.addEventListener('click', () => { roomSel = { g: groupOf(roomSel.light).id }; updateRoom(); });
    $('[data-sw=power]', box)?.addEventListener('click', ev => {
      const sw = ev.currentTarget, on = !sw.classList.contains('on');
      const ls = roomSel?.light ? [lightById(roomSel.light)] : membersOf(groupById(roomSel.g));
      setLights(ls.filter(Boolean), on ? { on: true } : { on: false });
      updateRoom();
    });
  }
  // live state
  const power = $('[data-sw=power]', box);
  if (l) {
    if (power) { power.classList.toggle('on', !!l.on); power.setAttribute('aria-checked', !!l.on); }
    $('.rs-head .sub', box).textContent = l.link === false ? 'Reconnecting…' : l.on ? `${l.bri}%` + (l.on && l.effect && l.effect !== 'none' ? ` · ${cap(l.effect)}` : '') : 'Off';
    const rgb = l.mode === 'rgb' && l._rgb ? l._rgb : lightRgb(l);
    setVar(box, 'c', rgbStr(rgb)); setVar(box, 'ink', inkFor(rgb));
    box.classList.toggle('on', !!l.on);
    updateLightControls(box, l);
  } else if (g) {
    const v = groupValue(g);
    if (power) { power.classList.toggle('on', v.on); power.setAttribute('aria-checked', v.on); }
    setVar(box, 'c', rgbStr(v.rgb)); setVar(box, 'ink', inkFor(v.rgb));
    box.classList.toggle('on', v.on);
    box.querySelectorAll('.rs-member').forEach(b => {
      const m = lightById(b.dataset.id);
      if (!m) return;
      const rgb = m.mode === 'rgb' && m._rgb ? m._rgb : lightRgb(m);
      setVar(b, 'c', rgbStr(rgb)); setVar(b, 'ink', inkFor(rgb));
      b.classList.toggle('on', !!m.on);
      $('[data-power]', b).setAttribute('aria-pressed', !!m.on);
      $('.sub', b).textContent = m.link === false ? 'Reconnecting…' : m.on ? `${m.bri}%` : 'Off';
    });
    const xy = v.colour && v.hs ? hsRgb(v.hs) : null;
    box.querySelectorAll('[data-colour]').forEach(b => {
      const c = rgbHs(hexRgb(b.dataset.colour));
      b.classList.toggle('active', !!(v.on && v.colour && v.hs && Math.abs(c.h - v.hs.h) < 4 && Math.abs(c.s - v.hs.s) < 0.06));
    });
  }
}

// ---------- layouts: swipe sideways anywhere to switch; always snaps to one ----------
function makePager() {
  const pager = $('#pager'), track = $('.track', pager), pages = [...track.children];
  let page = 0, follow = 0, timer = 0, lockUntil = 0;
  const at = layout => Math.max(0, pages.findIndex(p => +p.dataset.layout === layout));  // a layout's position
  const width = () => pager.clientWidth;  // a page (clientWidth − padding 12) + the track's gap (12)
  const fit = () => { pager.style.height = `${pages[page].offsetHeight + 12}px`; };
  const place = () => { track.style.transform = `translateX(${-page * width() - follow}px)`; };
  const go = (p, save = true) => {
    p = Math.max(0, Math.min(pages.length - 1, p));
    const changed = p !== page;
    peeking = false;
    page = p; follow = 0;
    track.classList.remove('following');
    place(); fit();
    pages.forEach((pg, i) => pg.inert = i !== page);  // the hidden layout takes no focus or clicks
    $('#dots').querySelectorAll('button').forEach((b, i) => { b.classList.toggle('active', i === page); b.setAttribute('aria-selected', i === page); });
    if (changed && save) post('layout', { page: +pages[page].dataset.layout });
    // the hidden layout isn't drawn: draw the one now shown (the shared pad again once its size has settled)
    if (changed && pages[page].id === 'page2') { updateRoom(); requestAnimationFrame(updateRoom); }
    if (changed && pages[page].id === 'page1' && state) updateCards();
  };
  // resize after the observer's callback: changing layout inside it is a ResizeObserver loop error
  const refit = new ResizeObserver(() => setTimeout(fit, 0));
  pages.forEach(p => refit.observe(p));
  // A sideways swipe (or Shift+wheel) anywhere: the layouts follow the fingers a little, and as soon as the
  // swipe has gone far enough it snaps to the next one; a short swipe springs back. Rows that scroll
  // sideways themselves (effects, icons) take the swipe first (they cancel the event).
  document.addEventListener('wheel', e => {
    if (e.defaultPrevented) return;
    const dx = Math.abs(e.deltaX) > Math.abs(e.deltaY) ? e.deltaX : e.shiftKey ? e.deltaY : 0;
    if (!dx) return;
    e.preventDefault();
    clearTimeout(timer);
    timer = setTimeout(() => { if (follow) go(page, false); }, 140);  // the swipe ended short: spring back
    if (Date.now() < lockUntil) return;  // momentum of a swipe that already switched
    const max = width() * 0.35;
    follow = Math.max(-max, Math.min(max, follow + dx));
    if ((page === 0 && follow < 0) || (page === pages.length - 1 && follow > 0)) follow /= 3;  // edges resist
    if (!peeking && state) { peeking = true; updateCards(); updateRoom(); }  // both layouts show while swiping
    track.classList.add('following');
    place();
    if (Math.abs(follow) > width() * 0.18) {
      const next = page + (follow > 0 ? 1 : -1);
      if (next >= 0 && next < pages.length) { lockUntil = Date.now() + 600; go(next); }
    }
  }, { passive: false });
  $('#dots').addEventListener('click', e => { const b = e.target.closest('[data-page]'); if (b) go(at(+b.dataset.page)); });
  window.addEventListener('resize', () => go(page, false));
  go(at(1), false);
  return { go, show: (layout, save) => go(at(layout), save), get page() { return page; } };
}
const pager = makePager();
let layoutApplied = false;

// ---------- render (called from Python with fresh state) ----------
window.render = function render(s) {
  s.lights.forEach(l => { if (l.id == null) l.id = l.alias; });  // older state (or mock data) without ids
  // keep optimistic local values for controls touched in the last moment
  if (state) s.lights.forEach(l => {
    const old = state.lights.find(x => x.alias === l.alias);
    if (!old) return;
    if (fresh('pow:' + l.alias)) l.on = old.on;
    if (fresh('bri:' + l.alias)) l.bri = old.bri;  // the light reports a new brightness a moment later
    if (fresh('col:' + l.alias)) { l.mode = old.mode; l.kelvin = old.kelvin; l.xy = old.xy; l._rgb = old._rgb; }
  });
  state = s;

  // rebuild cards only when their structure changes, otherwise update in place
  const sig = JSON.stringify(s.lights.map(cardStructure));
  if (sig !== structure) {
    structure = sig;
    const list = $('#lights');
    list.innerHTML = '';
    cards.clear();
    s.lights.forEach(l => { const c = buildCard(l); cards.set(l.alias, c); list.appendChild(c.el); });
    if (!s.lights.length) list.innerHTML = `<div class="empty"><b>No lights yet</b>Press “Add Light” to find Hue lights nearby.</div>`;
  }
  updateCards();
  updateRoom();
  if (!layoutApplied) { layoutApplied = true; pager.show(s.layout || 1, false); }  // the layout used last
  renderScan(s.scan);

  const msg = $('#msg');
  msg.hidden = !s.message;
  msg.textContent = s.message;
};
const render = window.render;

function renderScan(scan) {
  const box = $('#scan');
  const key = JSON.stringify(scan);
  if (box._key === key) return;
  box._key = key;
  if (!scan.scanning && !scan.results.length) {
    box.hidden = !box._shownEmpty;
    if (box._wasScanning) {
      box.hidden = false; box._shownEmpty = true;
      box.innerHTML = `<div class="row"><div class="meta"><div class="name">No new lights found</div><div class="sub">Make sure they're powered on and nearby.</div></div><button class="btn ghost" data-close>Done</button></div>`;
      $('[data-close]', box).addEventListener('click', () => { box.hidden = true; box._shownEmpty = false; });
    }
    box._wasScanning = false;
    return;
  }
  box.hidden = false;
  box._wasScanning = scan.scanning;
  box._shownEmpty = false;
  box.innerHTML = (scan.scanning ? `<div class="row"><div class="spinner"></div><div class="meta"><div class="name">Looking for lights…</div><div class="sub">This takes about 8 seconds</div></div></div>` : '<div class="section-label" style="padding:0">Found nearby</div>')
    + scan.results.map(r => `<div class="row"><div class="bulb">${ICONS.bulb}</div><div class="meta"><div class="name">${esc(r.name)}</div><div class="sub">${esc(r.address.slice(0, 8))}…</div></div><button class="btn" data-add="${esc(r.address)}" data-name="${esc(r.name)}">Add</button></div>`).join('');
  box.querySelectorAll('[data-add]').forEach(b => b.addEventListener('click', () => post('add', { name: b.dataset.name, address: b.dataset.add })));
}

// keep the popover sized to the content
new ResizeObserver(() => post('resize', { height: Math.ceil($('#app').getBoundingClientRect().height) })).observe($('#app'));
document.addEventListener('contextmenu', e => e.preventDefault());
document.addEventListener('keydown', e => { if (e.key === 'Escape' && !e.target.closest('input')) post('close'); });
post('ready');
