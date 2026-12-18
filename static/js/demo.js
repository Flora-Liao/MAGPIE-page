import * as THREE from 'three';
import { OrbitControls } from './OrbitControls.js';

const COL = {
  gt: [0x23, 0x96, 0x6a], pred: [0xc8, 0x45, 0x7f], both: [0xee, 0xa9, 0x3a],
  sel: [0xc8, 0x45, 0x7f],
};
const PAL = [[118, 150, 205], [86, 170, 165], [214, 186, 110], [150, 120, 140], [120, 150, 145], [226, 150, 90],
             [150, 175, 225], [175, 140, 110], [90, 135, 160]];   // muted, kin to the page palette; nothing near the magenta / green   // nothing near magenta (selected) or green (GT)
const PANELS = [['view', 'Selected view'], ['boxes', 'ROI + GT'], ['candidates', 'Candidates'],
                ['fun3du', 'Fun3DU'], ['affordbot', 'AffordBot'], ['ours', 'MAGPIE'], ['gt', 'Ground truth']];
const LEGEND = {
  compare: [['both', 'MAGPIE ∩ GT'], ['pred', 'MAGPIE only'], ['gt', 'GT only']],
  pred: [['pred', 'MAGPIE mask']],
  gt: [['gt', 'Ground-truth element']],
  cand: [['sel', 'Selected candidate'], ['pal', 'Other candidates'], ['gtl', 'Ground truth']],
  rgb: [],
};
const BASE_SIZE = 0.016;
const TOP_SCALE = 2.0;
const VIEW_DIST = 1.7;   // initial camera distance to the target (m)

const $ = (s) => document.querySelector(s);
const state = { mode: 'compare', xray: true, psize: 1, cur: null, cache: new Map(), token: 0 };

// ---------- three.js setup ----------
const host = $('#viewer');
const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
host.appendChild(renderer.domElement);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(50, 1, 0.01, 100);
camera.up.set(0, 0, 1);
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true; controls.dampingFactor = 0.08; controls.autoRotateSpeed = 1.2;
controls.screenSpacePanning = true;

const baseMat = new THREE.PointsMaterial({ size: BASE_SIZE, vertexColors: true, sizeAttenuation: true });
const topMat = new THREE.PointsMaterial({ size: BASE_SIZE * TOP_SCALE, vertexColors: true, sizeAttenuation: true });
let basePts = null, topPts = null;

function resize() {
  const w = host.clientWidth, h = host.clientHeight;
  renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix();
}
new ResizeObserver(resize).observe(host);
(function loop() { requestAnimationFrame(loop); controls.update(); renderer.render(scene, camera); })();

// ---------- data ----------
async function loadExample(ex) {
  if (state.cache.has(ex.id)) return state.cache.get(ex.id);
  const buf = await (await fetch(`static/demo/${ex.id}.bin`)).arrayBuffer();
  const n = ex.n;
  const q = new Int16Array(buf, 0, n * 3);
  const pos = new Float32Array(n * 3);
  for (let i = 0; i < n * 3; i++) pos[i] = q[i] / 1000;
  const d = { n, pos, rgb: new Uint8Array(buf, n * 6, n * 3), flags: new Uint8Array(buf, n * 9, n),
              cand: new Int8Array(buf, n * 10, n) };
  state.cache.set(ex.id, d);
  return d;
}

function buildColors(d, ex, mode) {
  const { n, rgb, flags, cand } = d;
  const base = new Float32Array(n * 3);
  const topIdx = [];
  const dim = mode === 'cand' ? 0.55 : 0;            // grey the scan behind the candidates
  for (let i = 0; i < n; i++) {
    let r = rgb[3 * i], g = rgb[3 * i + 1], b = rgb[3 * i + 2];
    if (dim) { const l = 0.3 * r + 0.59 * g + 0.11 * b; r = g = b = 110 + 0.5 * l; }
    base[3 * i] = r / 255; base[3 * i + 1] = g / 255; base[3 * i + 2] = b / 255;
    const f = flags[i], c = cand[i];
    if ((mode === 'compare' && f) || (mode === 'pred' && (f & 2)) || (mode === 'gt' && (f & 1)) ||
        (mode === 'cand' && (c >= 0 || (f & 1)))) topIdx.push(i);
  }
  const m = topIdx.length, tpos = new Float32Array(m * 3), tcol = new Float32Array(m * 3);
  const set = (k, c) => { tcol[3 * k] = c[0] / 255; tcol[3 * k + 1] = c[1] / 255; tcol[3 * k + 2] = c[2] / 255; };
  topIdx.forEach((i, k) => {
    tpos.set(d.pos.subarray(3 * i, 3 * i + 3), 3 * k);
    const f = flags[i], c = cand[i];
    if (mode === 'compare') set(k, f === 3 ? COL.both : f === 2 ? COL.pred : COL.gt);
    else if (mode === 'pred') set(k, COL.pred);
    else if (mode === 'gt') set(k, COL.gt);
    else if (c === ex.selected) set(k, COL.sel);
    else if (c >= 0) set(k, PAL[c % PAL.length]);
    else set(k, COL.gt);
  });
  return { base, tpos, tcol };
}

function render() {
  const ex = state.cur, d = ex && state.cache.get(ex.id);
  if (!d) return;
  const { base, tpos, tcol } = buildColors(d, ex, state.mode);
  if (basePts) { scene.remove(basePts); basePts.geometry.dispose(); }
  if (topPts) { scene.remove(topPts); topPts.geometry.dispose(); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(d.pos, 3));
  g.setAttribute('color', new THREE.BufferAttribute(base, 3));
  basePts = new THREE.Points(g, baseMat); scene.add(basePts);
  const t = new THREE.BufferGeometry();
  t.setAttribute('position', new THREE.BufferAttribute(tpos, 3));
  t.setAttribute('color', new THREE.BufferAttribute(tcol, 3));
  topPts = new THREE.Points(t, topMat); topPts.renderOrder = 1; scene.add(topPts);
  applyMaterial();
  drawLegend();
}

function applyMaterial() {
  baseMat.size = BASE_SIZE * state.psize; topMat.size = BASE_SIZE * TOP_SCALE * state.psize;
  topMat.depthTest = !state.xray; topMat.transparent = state.xray; topMat.needsUpdate = true;
}

function resetView() {
  const e = state.cur.eye, L = Math.hypot(e[0], e[1], e[2]) || 1, k = Math.min(L, VIEW_DIST) / L;
  camera.position.set(e[0] * k, e[1] * k, e[2] * k); controls.target.set(0, 0, 0); controls.update();
}

function drawLegend() {
  const swatch = { both: COL.both, pred: COL.pred, gt: COL.gt, sel: COL.sel, gtl: COL.gt };
  $('#legend').innerHTML = LEGEND[state.mode].map(([k, label]) => {
    const bg = k === 'pal' ? `conic-gradient(rgb(${PAL[0]}), rgb(${PAL[2]}), rgb(${PAL[1]}), rgb(${PAL[0]}))`
                           : `rgb(${swatch[k]})`;
    return `<span><i style="background:${bg}"></i>${label}</span>`;
  }).join('') + (state.mode === 'cand' && state.cur ? `<span>${state.cur.n_cand} candidates reach the Set-Selector</span>` : '');
}

// ---------- UI ----------
async function select(ex, card) {
  const token = ++state.token;
  document.querySelectorAll('.qcard').forEach((c) => c.classList.toggle('on', c === card));
  $('#hud-aff').textContent = ex.affordance;
  $('#hud-iou').textContent = `IoU ${ex.iou.toFixed(3)}`;
  $('#loading').classList.remove('hide');
  $('#stages').innerHTML = PANELS.map(([p, label]) =>
    `<figure class="stage${p === 'ours' ? ' ours' : ''}" data-label="${label}">
       <img src="static/demo/img/${ex.id}_${p}.jpg" alt="${label}" loading="lazy"><figcaption>${label}</figcaption></figure>`).join('');
  await loadExample(ex);
  if (token !== state.token) return;
  state.cur = ex; render(); resetView();
  $('#loading').classList.add('hide');
}

async function main() {
  const index = await (await fetch('static/demo/index.json')).json();
  const box = $('#queries');
  index.forEach((ex, i) => {
    const b = document.createElement('button');
    b.className = 'qcard';
    b.innerHTML = `<div class="q">${ex.query}</div>
      <div class="meta"><span class="chip">${ex.affordance}</span><span>${ex.n_cand} candidates</span><span>IoU ${ex.iou.toFixed(2)}</span></div>`;
    b.onclick = () => select(ex, b);
    box.appendChild(b);
    if (i === 0) select(ex, b);
  });
  // preload the rest in the background
  index.slice(1).forEach((ex) => loadExample(ex));
}

document.querySelectorAll('#modes button').forEach((b) => b.onclick = () => {
  document.querySelectorAll('#modes button').forEach((x) => x.classList.toggle('on', x === b));
  state.mode = b.dataset.mode; render();
});
$('#xray').onchange = (e) => { state.xray = e.target.checked; applyMaterial(); };
$('#psize').oninput = (e) => { state.psize = +e.target.value; applyMaterial(); };
$('#btn-reset').onclick = () => state.cur && resetView();
$('#btn-rotate').onclick = (e) => {
  controls.autoRotate = !controls.autoRotate; e.currentTarget.setAttribute('aria-pressed', controls.autoRotate);
};

// lightbox for the paper panels
const lb = $('#lightbox');
$('#stages').addEventListener('click', (e) => {
  const fig = e.target.closest('.stage'); if (!fig) return;
  lb.querySelector('img').src = fig.querySelector('img').src; lb.querySelector('p').textContent = fig.dataset.label;
  lb.hidden = false;
});
lb.onclick = () => { lb.hidden = true; };
document.addEventListener('keydown', (e) => { if (e.key === 'Escape') lb.hidden = true; });

// selector ablation bars (Table R1 of the public OpenReview discussion, AP50)
const BARS = [['Random', 10.6], ['Qwen2.5-VL-72B picks', 17.3], ['Qwen3.5-9B picks', 19.6],
              ['Set attention, no language', 18.2], ['No candidate self-attention', 27.2], ['Set-Selector (ours)', 35.5]];
$('#selbars').innerHTML = BARS.map(([k, v], i) =>
  `<div class="bar${i === BARS.length - 1 ? ' ours' : ''}"><span>${k}</span><div class="track"><div class="fill" data-w="${v / 40 * 100}"></div></div><span class="v">${v.toFixed(1)}</span></div>`).join('')
  + '<p class="note">AP<sub>50</sub>, SceneFun3D validation.</p>';
const fillBars = () => $('#selbars').querySelectorAll('.fill').forEach((f) => { f.style.width = f.dataset.w + '%'; });
new IntersectionObserver((es, ob) => es.forEach((e) => { if (e.isIntersecting) { fillBars(); ob.disconnect(); } }),
  { threshold: 0.2 }).observe($('#selbars'));
setTimeout(fillBars, 6000);   // fallback, e.g. for print or full-page capture

$('#copy-bib').onclick = async (e) => {
  await navigator.clipboard.writeText($('#bib-text').textContent);
  e.target.textContent = 'Copied'; setTimeout(() => { e.target.textContent = 'Copy'; }, 1500);
};

main();
