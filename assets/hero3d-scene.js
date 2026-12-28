// 귀코목 알지 — 대문 3D 지도 (three.js)
// 페이지 안 SVG 지도(#map svg)의 조각을 그대로 읽어 색 종이처럼 띄웁니다. 모양과 색은 tools/draw_facemap.py에서만 고칩니다.
//  - data-z: 그 조각이 떠 있는 높이(윗면)
//  - 고르기는 facemap.js와 data-focus로 주고받습니다(map-look, map-pick)
import * as THREE from 'three';
import { Line2 } from 'three/addons/lines/Line2.js';
import { LineMaterial } from 'three/addons/lines/LineMaterial.js';
import { LineGeometry } from 'three/addons/lines/LineGeometry.js';

const ORDER = ['ear', 'nose', 'throat'];
const CONF = {
  ear: { name: '귀', wipe: '#c9dcfa', z: 58, entry: [446, 317], waves: [468, 312, -42, 42, true, 12, 62, 2.2], flow: [14, .3, 4] },
  nose: { name: '코', wipe: '#c3e8d5', z: 36, entry: [141, 360], waves: [134, 362, 128, 196, true, 8, 44, 2.6], flow: [34, .09, 8] },
  throat: { name: '목', wipe: '#ffd7ad', z: 28, entry: [161, 403], waves: [154, 404, 134, 226, false, 10, 52, 1.9], flow: [22, .16, 7] }
};
const PALE = new THREE.Color('#fffcf7'); // 고르지 않은 부위는 이 색 쪽으로 옅어집니다
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const smooth = (a, b, v) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t); };
const easeOut = t => 1 - Math.pow(1 - t, 3);
const wx = x => x - 336, wy = y => 350 - y;

export function mount(map, { forceMotion = false } = {}) {
  const svg = map.querySelector('svg');
  const coarse = matchMedia('(pointer: coarse)').matches;
  const reduceMQ = matchMedia('(prefers-reduced-motion: reduce)');
  let motionOn = forceMotion || !reduceMQ.matches;
  reduceMQ.addEventListener('change', () => { if (!forceMotion) motionOn = !reduceMQ.matches; });

  /* ---------- 그림에서 점 읽기 ---------- */
  const NS = 'http://www.w3.org/2000/svg';
  const sampler = document.createElementNS(NS, 'svg');
  sampler.setAttribute('aria-hidden', 'true');
  sampler.style.cssText = 'position:absolute;left:-9999px;top:0;width:1px;height:1px;visibility:hidden';
  document.body.appendChild(sampler);
  function sample(d, step) { // 상대 좌표 조각도 있어 전체를 재고, 뛰는 곳에서 나눕니다
    const p = document.createElementNS(NS, 'path');
    p.setAttribute('d', d); sampler.appendChild(p);
    const L = p.getTotalLength(), n = Math.max(2, Math.ceil(L / step)), runs = [[]];
    for (let i = 0; i <= n; i++) {
      const q = p.getPointAtLength(L * i / n), run = runs[runs.length - 1], b = run[run.length - 1];
      if (b && Math.hypot(q.x - b[0], q.y - b[1]) > step * 1.6) runs.push([[q.x, q.y]]); else run.push([q.x, q.y]);
    }
    p.remove();
    return runs.filter(r => r.length > 2);
  }
  function pointsOf(el) {
    if (el.tagName === 'path') return sample(el.getAttribute('d'), 1.6);
    const n = k => +el.getAttribute(k), rot = /rotate\(([-\d.]+)/.exec(el.getAttribute('transform') || ''), a = rot ? rot[1] * Math.PI / 180 : 0, pts = [];
    for (let i = 0; i <= 64; i++) {
      const t = i / 64 * Math.PI * 2, x = Math.cos(t) * n('rx'), y = Math.sin(t) * n('ry');
      pts.push([n('cx') + x * Math.cos(a) - y * Math.sin(a), n('cy') + x * Math.sin(a) + y * Math.cos(a)]);
    }
    return [pts];
  }

  /* ---------- 덧층: 누르는 곳과 이름표 ---------- */
  const glBox = document.createElement('div');
  glBox.className = 'map-gl';
  glBox.innerHTML = '<canvas aria-hidden="true"></canvas><div class="map-labels"></div>';
  map.appendChild(glBox);
  const canvas = glBox.querySelector('canvas'), labelsEl = glBox.querySelector('.map-labels');
  let wipe = document.querySelector('.page-wipe');
  if (!wipe) { wipe = document.createElement('div'); wipe.className = 'page-wipe'; wipe.setAttribute('aria-hidden', 'true'); document.body.appendChild(wipe); }

  /* ---------- 장면 ---------- */
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
  renderer.setClearColor(0xffffff, 0);
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(26, 1, 10, 6000), root = new THREE.Group();
  scene.add(root);
  const lineMats = [], tints = [], anchors = [];
  const state = Object.fromEntries(ORDER.map(r => [r, { fade: 1, lift: 0, inten: 0 }]));
  const groups = Object.fromEntries(ORDER.map(r => { const g = new THREE.Group(); root.add(g); return [r, g]; }));

  function tint(mat, r, k = 1) { const base = mat.color.clone().multiplyScalar(k); mat.color.copy(base); tints.push({ mat, r, base }); return mat; }
  function lineMat(color, width, r, opacity = 1) {
    const m = new LineMaterial({ color, linewidth: width, worldUnits: true, transparent: opacity < 1, opacity });
    lineMats.push(m);
    return tint(m, r);
  }
  function line(pts, z, mat) {
    const g = new LineGeometry(), pos = [];
    for (const [x, y] of pts) pos.push(wx(x), wy(y), z);
    g.setPositions(pos);
    const l = new Line2(g, mat);
    l.userData.segs = pts.length - 1;
    return l;
  }

  svg.querySelectorAll('[data-z]').forEach(el => {
    const layer = el.closest('.m-layer'), r = layer ? layer.dataset.r : null, parent = r ? groups[r] : root;
    const z = +el.dataset.z, runs = pointsOf(el), fill = el.getAttribute('fill'), stroke = el.getAttribute('stroke');
    const see = +(el.getAttribute('fill-opacity') || 1), cochlea = el.classList.contains('m-cochlea');
    if (fill && fill !== 'none') {
      const thick = z ? 5 : 16;
      const face = tint(new THREE.MeshBasicMaterial({ color: fill, transparent: see < 1, opacity: see, depthWrite: see === 1, side: THREE.DoubleSide }), r);
      const side = see < 1 ? face : tint(new THREE.MeshBasicMaterial({ color: fill, side: THREE.DoubleSide }), r, .8); // 종이 옆면은 조금 짙게
      runs.forEach(pts => {
        const shape = new THREE.Shape(pts.map(([x, y]) => new THREE.Vector2(wx(x), wy(y))));
        const geo = see < 1 ? new THREE.ShapeGeometry(shape) : new THREE.ExtrudeGeometry(shape, { depth: thick, bevelEnabled: false });
        const m = new THREE.Mesh(geo, see < 1 ? face : [face, side]);
        m.position.z = see < 1 ? z : z - thick;
        parent.add(m);
      });
    }
    if (stroke) {
      const mat = lineMat(stroke, +el.getAttribute('stroke-width'), r), dash = el.hasAttribute('stroke-dasharray');
      if (cochlea) { // 달팽이관은 제자리에서 천천히 돕니다
        const c = [379, 317], g = new THREE.Group();
        g.position.set(wx(c[0]), wy(c[1]), z + 1.2);
        runs.forEach(pts => g.add(line(pts.map(([x, y]) => [x - c[0] + 336, y - c[1] + 350]), 0, mat)));
        parent.add(g); parent.userData.cochlea = g;
      } else runs.forEach(pts => {
        if (!dash) { parent.add(line(pts, z + 1.2, mat)); return; }
        for (let i = 0; i + 1 < pts.length; i += 2) parent.add(line(pts.slice(i, i + 2), z + 1.2, mat));
      });
    }
  });

  /* ---------- 길, 흐르는 점, 파동 ---------- */
  const routes = {}, flows = {}, waves = {};
  const colorOf = {};
  ORDER.forEach(r => {
    const c = CONF[r], path = svg.querySelector(`#route-${r}`), color = path.getAttribute('stroke');
    colorOf[r] = color;
    const pts = sample(path.getAttribute('d'), 2)[0];
    routes[r] = line(pts, c.z, lineMat(color, 3.6, r));
    groups[r].add(routes[r]);

    const [count, speed, spread] = c.flow, pos = new Float32Array(count * 3);
    const seed = Array.from({ length: count }, () => ({ o: Math.random(), s: .7 + Math.random() * .6, j: Math.random() * 2 - 1, w: Math.random() * 6.28 }));
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    const dot = document.createElement('canvas'); dot.width = dot.height = 32;
    const g2 = dot.getContext('2d'); g2.fillStyle = '#fff'; g2.beginPath(); g2.arc(16, 16, 14, 0, 7); g2.fill();
    const mat = new THREE.PointsMaterial({ color: '#ffffff', size: 11, map: new THREE.CanvasTexture(dot), transparent: true, opacity: 0, alphaTest: .3, depthWrite: false });
    const cloud = new THREE.Points(geo, mat); cloud.frustumCulled = false; groups[r].add(cloud);
    let ph = 0;
    flows[r] = { mat, update(dt, inten) {
      ph += dt * speed * (.6 + inten * .9);
      seed.forEach((s, i) => {
        const u = (s.o + ph * s.s) % 1, at = u * (pts.length - 1), a = Math.min(pts.length - 2, Math.floor(at)), f = at - a, A = pts[a], B = pts[a + 1];
        const dx = B[0] - A[0], dy = B[1] - A[1], l = Math.hypot(dx, dy) || 1, off = (s.j + Math.sin(s.w + ph * 9) * .3) * spread * Math.sin(u * Math.PI);
        pos[i * 3] = wx(A[0] + dx * f - dy / l * off); pos[i * 3 + 1] = wy(A[1] + dy * f + dx / l * off); pos[i * 3 + 2] = c.z + 2 + s.j * 3;
      });
      geo.attributes.position.needsUpdate = true;
    } };

    const [cx, cy, a0, a1, inward, r0, r1, period] = c.waves, arc = [];
    for (let i = 0; i <= 28; i++) { const a = (a0 + (a1 - a0) * i / 28) * Math.PI / 180; arc.push([336 + Math.cos(a), 350 + Math.sin(a)]); }
    const list = [0, 1, 2].map(() => {
      const m = new LineMaterial({ color, linewidth: 2.6, transparent: true, opacity: 0, depthWrite: false }); lineMats.push(m);
      const l = line(arc, 0, m); l.position.set(wx(cx), wy(cy), c.z); groups[r].add(l);
      return { l, m };
    });
    let wp = 0;
    waves[r] = { update(dt, gain) {
      wp += dt / period;
      list.forEach((w, i) => { const k = (wp + i / 3) % 1, rr = r0 + (r1 - r0) * (inward ? 1 - k : k); w.l.scale.set(rr, rr, 1); w.m.opacity = Math.sin(k * Math.PI) * gain; });
    } };

    // 정류장, 이름표
    svg.querySelectorAll(`.m-layer[data-r="${r}"] .m-stop`).forEach(s => {
      const ci = s.querySelector('circle'), t = s.querySelector('text'), x = +ci.getAttribute('cx'), y = +ci.getAttribute('cy');
      const ring = new THREE.Mesh(new THREE.CircleGeometry(5.8, 28), tint(new THREE.MeshBasicMaterial({ color }), r));
      const core = new THREE.Mesh(new THREE.CircleGeometry(3.4, 28), new THREE.MeshBasicMaterial({ color: '#ffffff' }));
      ring.position.set(wx(x), wy(y), c.z + 5); core.position.set(wx(x), wy(y), c.z + 5.6);
      const mark = new THREE.Group(); mark.add(ring, core); groups[r].add(mark);
      const obj = new THREE.Object3D(); obj.position.set(wx(+t.getAttribute('x')), wy(+t.getAttribute('y') - 6), c.z + 5); groups[r].add(obj);
      const lead = s.querySelector('.m-lead');
      if (lead) sample(lead.getAttribute('d'), 4).forEach(p => mark.add(line(p, c.z + 4.4, lineMat(color, 1.8, r))));
      const el = document.createElement('span');
      el.className = 'map-lab'; el.dataset.r = r; el.textContent = t.textContent; el.setAttribute('aria-hidden', 'true');
      labelsEl.appendChild(el);
      anchors.push({ obj, el, mark, r, key: s.classList.contains('key'), al: { middle: '-50%', end: '-100%' }[t.getAttribute('text-anchor')] || '0%' });
    });
    // 누르는 곳
    const pinC = svg.querySelector(`.m-pin[data-r="${r}"] circle`);
    const obj = new THREE.Object3D(); obj.position.set(wx(+pinC.getAttribute('cx')), wy(+pinC.getAttribute('cy')), 20); root.add(obj);
    const pinLine = svg.querySelector(`.fm-hit[data-r="${r}"] .m-pinline`).getAttribute('d');
    root.add(line(sample(pinLine, 4)[0], 20, lineMat(color, 2.4, r)));
    const pin = document.createElement('button');
    pin.type = 'button'; pin.className = 'map-pin'; pin.dataset.r = r; pin.textContent = c.name;
    pin.setAttribute('aria-label', `${c.name} 고르기`);
    labelsEl.appendChild(pin);
    anchors.push({ obj, el: pin, pin: true });
    pin.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') look(r); });
    pin.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse') look(null); });
    pin.addEventListener('click', e => pick(r, e.detail === 0));
    c.pin = pin;
  });

  /* ---------- 고르기: data-focus로 주고받습니다 ---------- */
  const say = (name, detail) => map.dispatchEvent(new CustomEvent(name, { detail }));
  let looked = null;
  function look(r) { if (looked !== r) { looked = r; map.classList.toggle('is-hot', !!r); say('map-look', r); } }
  const pick = (r, byKey = false) => say('map-pick', { r, byKey });
  let focus = map.getAttribute('data-focus');
  const onFocus = () => { focus = map.getAttribute('data-focus'); ORDER.forEach(r => CONF[r].pin.classList.toggle('is-on', r === focus)); wake(); };
  new MutationObserver(onFocus).observe(map, { attributes: true, attributeFilter: ['data-focus'] });

  const hits = ORDER.map(r => {
    const n = svg.querySelector(`.fm-hit[data-r="${r}"] .fm-zone`).getAttribute('points').trim().split(/[\s,]+/).map(Number), v = [];
    for (let i = 0; i < n.length; i += 2) v.push(new THREE.Vector2(wx(n[i]), wy(n[i + 1])));
    const m = new THREE.Mesh(new THREE.ShapeGeometry(new THREE.Shape(v)), new THREE.MeshBasicMaterial());
    m.position.z = CONF[r].z; m.visible = true; m.material.colorWrite = false; m.material.depthWrite = false; m.userData.r = r; root.add(m);
    return m;
  });
  const ray = new THREE.Raycaster(), ptr = new THREE.Vector2(), par = { x: 0, y: 0, tx: 0, ty: 0 };
  function at(e) {
    const b = canvas.getBoundingClientRect();
    ptr.set((e.clientX - b.left) / b.width * 2 - 1, 1 - (e.clientY - b.top) / b.height * 2);
    ray.setFromCamera(ptr, camera);
    const h = ray.intersectObjects(hits, false)[0];
    return h ? h.object.userData.r : null;
  }
  addEventListener('pointermove', e => { if (e.pointerType !== 'touch') { par.tx = e.clientX / innerWidth * 2 - 1; par.ty = e.clientY / innerHeight * 2 - 1; } }, { passive: true });
  canvas.addEventListener('pointermove', e => { if (e.pointerType === 'mouse') look(at(e)); });
  canvas.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse') look(null); });
  canvas.addEventListener('click', e => { const r = at(e); if (r) pick(r); });

  /* ---------- 들어가기: 그 부위로 다가가며 연한 색으로 덮고 넘어갑니다 ---------- */
  let trans = null; const timers = [];
  document.querySelectorAll('#ways .way-go').forEach(a => a.addEventListener('click', e => {
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button > 0) return;
    const r = a.closest('.way').dataset.r, box = canvas.getBoundingClientRect();
    if (trans || !motionOn || box.bottom < 80 || box.top > innerHeight - 80) return; // 지도가 안 보이면 바로 이동
    e.preventDefault();
    const [ex, ey] = CONF[r].entry, to = root.localToWorld(new THREE.Vector3(wx(ex), wy(ey), CONF[r].z)), s = to.clone().project(camera);
    wipe.style.setProperty('--x', box.left + (s.x + 1) / 2 * box.width + 'px');
    wipe.style.setProperty('--y', box.top + (1 - s.y) / 2 * box.height + 'px');
    wipe.style.setProperty('--wc', CONF[r].wipe);
    wipe.classList.remove('go');
    trans = { t0: performance.now(), to, from: camera.position.clone() };
    timers.push(setTimeout(() => wipe.classList.add('go'), 420));
    timers.push(setTimeout(() => {
      if (a.pathname === `/${r}/`) { try { sessionStorage.setItem('entrg-arrive', r); } catch (err) {} }
      location.href = a.href;
    }, 900));
  }));
  addEventListener('pageshow', e => { // 뒤로 왔을 때 장면을 원래대로
    if (!e.persisted) return;
    timers.splice(0).forEach(clearTimeout);
    trans = null; wipe.classList.remove('go'); home(); last = performance.now();
  });

  /* ---------- 크기 ---------- */
  const HOME = new THREE.Vector3(); let W = 1, H = 1;
  function home() { camera.position.copy(HOME); camera.lookAt(0, 0, 0); camera.updateProjectionMatrix(); }
  function resize() {
    const b = glBox.getBoundingClientRect();
    W = Math.max(1, Math.round(b.width)); H = Math.max(1, Math.round(b.height));
    renderer.setSize(W, H, false);
    lineMats.forEach(m => m.resolution.set(W, H));
    camera.aspect = W / H;
    HOME.set(0, 0, 290 / Math.tan(THREE.MathUtils.degToRad(13)) * 1.03);
    if (!trans) home();
    camera.updateProjectionMatrix(); wake();
  }

  /* ---------- 프레임 ---------- */
  const tmp = new THREE.Vector3(), small = matchMedia('(max-width: 600px)');
  let T = 0, last = performance.now(), raf = 0, running = true, first = true;
  function wake() { if (!motionOn && running && !raf) raf = requestAnimationFrame(frame); }
  function frame(now) {
    raf = 0;
    const dt = clamp((now - last) / 1000, 0, .05); last = now;
    if (motionOn) T += dt;
    const I = motionOn ? T : 99, k = motionOn ? 1 - Math.exp(-dt * 7) : 1, live = smooth(1.2, 2, I);
    ORDER.forEach(r => {
      const s = state[r], on = focus === r;
      s.fade += ((focus && !on ? .4 : 1) - s.fade) * k;
      s.lift += ((on ? 26 : 0) - s.lift) * k;
      s.inten += ((on ? 1 : 0) - s.inten) * k;
      groups[r].position.z = s.lift;
      routes[r].geometry.instanceCount = Math.ceil(routes[r].userData.segs * easeOut(smooth(.2, 1.6, I)));
      flows[r].mat.opacity = live * s.fade * .95;
      if (motionOn || first) { flows[r].update(motionOn ? dt : 0, s.inten); waves[r].update(motionOn ? dt : .3, live * s.fade * .9); }
    });
    tints.forEach(({ mat, r, base }) => mat.color.copy(base).lerp(PALE, r ? 1 - state[r].fade : 0));
    if (motionOn && groups.ear.userData.cochlea) groups.ear.userData.cochlea.rotation.z -= dt * (.3 + state.ear.inten * 1.6);

    if (!trans) {
      const tx = motionOn ? (coarse ? Math.sin(T * .5) * .8 : par.tx) : -.5, ty = motionOn ? (coarse ? Math.sin(T * .37) * .5 : par.ty) : .2, pk = motionOn ? 1 - Math.exp(-dt * 3) : 1;
      par.x += (tx - par.x) * pk; par.y += (ty - par.y) * pk;
      root.rotation.set(par.y * .14, par.x * .3, 0);
    } else {
      const u = clamp((now - trans.t0) / 900), e = u * u * u;
      camera.position.lerpVectors(trans.from, tmp.copy(trans.to).setZ(trans.to.z + 70), e);
      camera.lookAt(tmp.copy(trans.to).multiplyScalar(easeOut(u)));
    }
    camera.updateMatrixWorld(); root.updateMatrixWorld(true);
    anchors.forEach(a => {
      a.obj.getWorldPosition(tmp).project(camera);
      const x = ((tmp.x + 1) / 2 * W).toFixed(1), y = ((1 - tmp.y) / 2 * H).toFixed(1);
      if (a.pin) { a.el.style.transform = `translate(${x}px, ${y}px)`; a.el.style.visibility = trans ? 'hidden' : ''; return; }
      a.el.style.transform = `translate(${x}px, ${y}px) translate(${a.al}, -50%)`;
      const show = focus ? focus === a.r : (a.key || !small.matches);
      a.mark.visible = show; a.el.classList.toggle('on', !trans && I > 1 && show);
    });
    renderer.render(scene, camera);
    if (first) { first = false; map.classList.add('is-3d'); }
    if (running && (motionOn || trans)) raf = requestAnimationFrame(frame);
  }
  function setRunning(v) {
    if (v === running) return;
    running = v;
    cancelAnimationFrame(raf); raf = 0;
    if (v) { last = performance.now(); raf = requestAnimationFrame(frame); }
  }
  new ResizeObserver(resize).observe(glBox);
  resize(); onFocus();
  if (!raf) raf = requestAnimationFrame(frame);
  if ('IntersectionObserver' in window) new IntersectionObserver(es => setRunning(es[0].isIntersecting && !document.hidden)).observe(map);
  document.addEventListener('visibilitychange', () => setRunning(!document.hidden));
}
