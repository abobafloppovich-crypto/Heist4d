// Headless-смоук heist3d.html: стабы THREE/DOM/WebAudio + прогон игрового цикла.
// Цель — поймать рантайм-ошибки в генерации города и обновлениях без браузера.
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const target = process.argv[2] || 'heist3d.html';
const html = fs.readFileSync(path.resolve(root, target), 'utf8');
const m = html.match(/<script type="module">([\s\S]*?)<\/script>/);
if (!m) { console.error('не нашёл module-скрипт'); process.exit(1); }
const code = m[1];

let errors = [];
process.on('uncaughtException', e => { errors.push('uncaught: ' + e.message + '\n' + (e.stack || '').split('\n').slice(0, 4).join('\n')); });

// ---------- generic mutable proxy ----------
const num = v => (typeof v === 'number' && isFinite(v) ? v : 0);
function mk(tag, extra = {}) {
  const store = Object.assign({ __tag: tag }, extra);
  const fn = new Proxy(function () { }, {
    apply(t, th, args) { return proxy(); },
    get(t, k) { if (k === Symbol.toPrimitive) return () => 0; return proxy(); },
  });
  function proxy() {
    return new Proxy(store, {
      get(t, k) {
        if (k in t) return t[k];
        if (k === Symbol.toPrimitive || k === 'valueOf') return () => 0;
        if (k === 'then') return undefined;
        if (typeof k === 'symbol') return undefined;
        // методы THREE/DOM: возвращаем вызываемый прокси
        const f = function (...a) { return proxy(); };
        Object.setPrototypeOf(f, Object.create(null));
        return new Proxy(f, {
          get(_, kk) {
            if (kk === 'length') return 0;
            if (kk === 'x' || kk === 'y' || kk === 'z' || kk === 'width' || kk === 'height' || kk === 'opacity') return 0;
            if (kk === 'style') return proxy();
            return proxy();
          },
          set(_, kk, v) { return true; },
          apply(_, __, a) { return proxy(); },
        });
      },
      set(t, k, v) { t[k] = v; return true; },
      has() { return true; },
    });
  }
  return proxy();
}

// ---------- вектороподобный объект ----------
class V3 {
  constructor(x = 0, y = 0, z = 0) { this.x = x; this.y = y; this.z = z; }
  set(x, y, z) { this.x = x; this.y = y; this.z = z; return this; }
  copy(v) { this.x = v.x; this.y = v.y; this.z = v.z; return this; }
  clone() { return new V3(this.x, this.y, this.z); }
  add(v) { this.x += v.x; this.y += v.y; this.z += v.z; return this; }
  sub(v) { this.x -= v.x; this.y -= v.y; this.z -= v.z; return this; }
  multiplyScalar(s) { this.x *= s; this.y *= s; this.z *= s; return this; }
  lengthSq() { return this.x ** 2 + this.y ** 2 + this.z ** 2; }
  length() { return Math.sqrt(this.lengthSq()); }
  normalize() { const l = this.length() || 1; return this.multiplyScalar(1 / l); }
  distanceTo(v) { return Math.hypot(this.x - v.x, this.y - v.y, this.z - v.z); }
  setFromMatrixPosition(m) { return this; }
  applyQuaternion() { return this; }
  setScalar(v) { this.x = v; this.y = v; this.z = v; return this; }
  addScaledVector(v, a) { this.x += v.x * a; this.y += v.y * a; this.z += v.z * a; return this; }
  subVectors(a, b) { this.x = a.x - b.x; this.y = a.y - b.y; this.z = a.z - b.z; return this; }
  addVectors(a, b) { this.x = a.x + b.x; this.y = a.y + b.y; this.z = a.z + b.z; return this; }
  divideScalar(v) { this.x /= v; this.y /= v; this.z /= v; return this; }
  multiply(v) { this.x *= v.x; this.y *= v.y; this.z *= v.z; return this; }
  setLength(l) { const n = this.length() || 1; return this.multiplyScalar(l / n); }
  negate() { this.x = -this.x; this.y = -this.y; this.z = -this.z; return this; }
  lerp(v, a) { this.x += (v.x - this.x) * a; this.y += (v.y - this.y) * a; this.z += (v.z - this.z) * a; return this; }
  lerpVectors(a, b, t) { return this.copy(a).lerp(b, t); }
  dot(v) { return this.x * v.x + this.y * v.y + this.z * v.z; }
  cross(v) { const { x, y, z } = this; this.x = y * z - z * v.y; this.y = z * v.x - x * z; this.z = x * v.y - y * v.x; return this; }
  crossVectors() { return this; }
  applyMatrix4() { return this; }
  applyEuler() { return this; }
  toArray(a = [], o = 0) { a[o] = this.x; a[o + 1] = this.y; a[o + 2] = this.z; return a; }
  fromArray(a) { this.x = a[0]; this.y = a[1]; this.z = a[2]; return this; }
  equals(v) { return this.x === v.x && this.y === v.y && this.z === v.z; }
  manhattanLength() { return Math.abs(this.x) + Math.abs(this.y) + Math.abs(this.z); }
  min(v) { this.x = Math.min(this.x, v.x); this.y = Math.min(this.y, v.y); this.z = Math.min(this.z, v.z); return this; }
  max(v) { this.x = Math.max(this.x, v.x); this.y = Math.max(this.y, v.y); this.z = Math.max(this.z, v.z); return this; }
}
const chain = () => new Proxy({}, { get: (t, k) => (k in t ? t[k] : () => chain()), set: (t, k, v) => (t[k] = v, true) });

const anyObj = () => new Proxy({}, {
  get(t, k) {
    if (k in t) return t[k];
    if (k === 'position' || k === 'rotation' || k === 'scale') return new V3();
    if (k === 'children') return [];
    if (k === 'userData') return {};
    if (k === 'visible') return true;
    if (k === 'x' || k === 'y' || k === 'z') return 0;
    t[k] = (...a) => anyObj();
    return t[k];
  },
  set(t, k, v) { t[k] = v; return true; },
});
const Any = class { constructor() { return anyObj(); } };
const mcolor = () => ({ r: 1, g: 1, b: 1, set() { return this; }, setHex() { return this; }, setHSL() { return this; }, getHex() { return 0; }, copy() { return this; }, clone() { return mcolor(); }, multiplyScalar() { return this; }, lerp() { return this; } });
function Geo() { return chain(); }
const THREE = new Proxy({
  Vector3: V3, Vector2: V3, Euler: V3, Color: class { constructor(c) { this.r = 1; this.g = 1; this.b = 1; } set() { return this; } setHex() { return this; } getHex() { return 0; } setRGB() { return this; } },
  Mesh: class { constructor(g, mat) { this.geometry = g || Geo(); this.material = mat || {}; this.position = new V3(); this.rotation = new V3(); this.scale = new V3(1, 1, 1); this.children = []; this.visible = true; this.userData = {}; this.isMesh = true; this.isSprite = false; }
    add(...o) { this.children.push(...o); return this; } remove(o) { const i = this.children.indexOf(o); if (i >= 0) this.children.splice(i, 1); return this; }
    traverse(f) { f(this); this.children.forEach(c => c.traverse && c.traverse(f)); } clone() { return new THREE.Mesh(this.geometry, this.material); } getWorldPosition(v) { return v || new V3(); } updateMatrixWorld() { } updateMatrix() { } lookAt() { } },
  Group: class { constructor() { this.children = []; this.position = new V3(); this.rotation = new V3(); this.scale = new V3(1, 1, 1); this.visible = true; this.userData = {}; this.isGroup = true; }
    add(...o) { this.children.push(...o); return this; } remove(o) { const i = this.children.indexOf(o); if (i >= 0) this.children.splice(i, 1); return this; }
    traverse(f) { f(this); this.children.forEach(c => c.traverse && c.traverse(f)); } clone() { return new THREE.Group(); } updateMatrixWorld() { } updateMatrix() { } getWorldPosition(v) { return v || new V3(); } },
  Scene: class { constructor() { this.children = []; this.fog = null; this.background = null; this.position = new V3(); } add(...o) { this.children.push(...o); } remove(o) { const i = this.children.indexOf(o); if (i >= 0) this.children.splice(i, 1); } traverse(f) { f(this); this.children.forEach(c => c.traverse && c.traverse(f)); } },
  Object3D: class { constructor() { this.position = new V3(); this.rotation = new V3(); this.scale = new V3(1, 1, 1); this.children = []; this.visible = true; } add() { } remove() { } updateMatrixWorld() { } },
  PerspectiveCamera: class { constructor() { this.position = new V3(); this.rotation = new V3(); this.fov = 74; this.near = .1; this.far = 240; this.children = []; } lookAt() { } updateMatrixWorld() { } updateProjectionMatrix() { } setFromMatrixPosition() { } add(...c) { this.children.push(...c); } remove(c) { const i = this.children.indexOf(c); if (i >= 0) this.children.splice(i, 1); } traverse(f) { f(this); this.children.forEach(x => x.traverse && x.traverse(f)); } attach(o) { return o; } detach(o) { return o; } },
  WebGLRenderer: class { constructor() { this.domElement = el('canvas'); this.shadowMap = { enabled: false }; this.capabilities = { isWebGL2: true }; this.info = { render: {} }; } setSize() { } render() { } setPixelRatio() { } getPixelRatio() { return 1; } getContext() { return {}; } setClearColor() { } dispose() { } },
  Raycaster: class { constructor() { this.far = 100; this.near = 0; } setFromCamera() { } intersectObjects() { return []; } intersectObject() { return []; } set() { } },
  BufferGeometry: class { constructor() { this.attributes = {}; } setAttribute(n, a) { this.attributes[n] = a; } setDrawRange() { } dispose() { } },
  BufferAttribute: class { constructor(arr, n) { this.array = arr; this.itemSize = n; this.count = arr.length / n; } setUsage() { return this; } },
  Float32BufferAttribute: class { constructor(arr, n) { this.array = arr; this.itemSize = n; } },
  Points: class { constructor(g, mat) { this.geometry = g; this.material = mat; this.position = new V3(); this.visible = true; } add() { } },
  Sprite: class { constructor(mat) { this.material = mat; this.position = new V3(); this.scale = new V3(1, 1, 1); this.visible = true; } add() { } remove() { } clone() { return this; } },
  SpriteMaterial: class { constructor(o) { this.color = mcolor(); Object.assign(this, o || {}); if (o && o.color !== undefined) this.color = mcolor(); } },
  MeshBasicMaterial: class { constructor(o) { this.color = mcolor(); Object.assign(this, o || {}); if (o && o.color !== undefined) this.color = mcolor(); } },
  MeshStandardMaterial: class { constructor(o) { this.color = mcolor(); Object.assign(this, o || {}); if (o && o.color !== undefined) this.color = mcolor(); } },
  MeshLambertMaterial: class { constructor(o) { this.color = mcolor(); Object.assign(this, o || {}); if (o && o.color !== undefined) this.color = mcolor(); } },
  LineBasicMaterial: class { constructor(o) { this.color = mcolor(); Object.assign(this, o || {}); if (o && o.color !== undefined) this.color = mcolor(); } },
  PointsMaterial: class { constructor(o) { this.color = mcolor(); Object.assign(this, o || {}); if (o && o.color !== undefined) this.color = mcolor(); } },
  BoxGeometry: Geo, PlaneGeometry: Geo, SphereGeometry: Geo, CylinderGeometry: Geo, CircleGeometry: Geo, RingGeometry: Geo, TorusGeometry: Geo,
  AmbientLight: class { constructor(c, i) { this.color = mcolor(); this.intensity = i; } clone() { return this; } add() { } remove() { } },
  DirectionalLight: class { constructor(c, i) { this.color = mcolor(); this.intensity = i; this.position = new V3(); this.target = { position: new V3(), updateMatrixWorld() { } }; this.shadow = { mapSize: { set() { }, width: 1024, height: 1024 }, camera: { left: 0, right: 0, top: 0, bottom: 0, near: 0, far: 0, updateProjectionMatrix() { } } }; } clone() { return this; } add() { } remove() { } },
  PointLight: class { constructor() { this.position = new V3(); this.intensity = 1; this.color = mcolor(); } clone() { return this; } add() { } remove() { } },
  SpotLight: class { constructor() { this.color = mcolor(); this.position = new V3(); this.target = { position: new V3(), updateMatrixWorld() { } }; this.intensity = 1; } clone() { return this; } add() { } remove() { } },
  HemisphereLight: class { constructor() { this.position = new V3(); } },
  CanvasTexture: class { constructor(c) { this.image = c; this.colorSpace = ''; this.repeat = new V3(1, 1, 1); this.offset = new V3(); this.center = new V3(); this.wrapS = 0; this.wrapT = 0; this.magFilter = 0; this.minFilter = 0; this.needsUpdate = false; } set anisotropy(v) { } dispose() { } },
  Texture: class { constructor() { this.repeat = new V3(1, 1, 1); this.offset = new V3(); } dispose() { } },
  TextureLoader: class { load() { return anyObj(); } },
  MeshDepthMaterial: class { constructor() { } },
  AdditiveBlending: 2, DoubleSide: 2, FrontSide: 0, BackSide: 1, SRGBColorSpace: 'srgb', PCFSoftShadowMap: 2,
  MathUtils: { lerp: (a, b, t) => a + (b - a) * t, randFloat: (a, b) => (a + b) / 2, clamp: (v, a, b) => Math.max(a, Math.min(b, v)) },
  PMREMGenerator: class { fromScene() { return { texture: {} }; } compileEquirectangularShader() { } dispose() { } },
  WebGLRenderTarget: class { constructor() { this.texture = {}; } },
  LoopOnce: 0, ReverseSubtractingEquation: 1, OneMinusSrcAlpha: 2, NotEqualDepth: 3, RepeatWrapping: 1000, ClampToEdgeWrapping: 1001,
  Fog: Any, FogExp2: Any, Box3: Any, Vector4: Any, Matrix4: Any, Matrix3: Any, Quaternion: Any, Plane: Any, Line: Any,
  LineSegments: Any, ShaderMaterial: Any, MeshPhysicalMaterial: Any, LineLoop: Any, InstancedMesh: Any, Layers: Any,
}, {
  get(t, k) { if (k in t) return t[k]; return Any; },
});

// ---------- DOM ----------
const listeners = { window: {}, els: new Map() };
function el(id) {
  const style = new Proxy({ setProperty() { }, removeProperty() { }, getPropertyValue() { return ''; } }, { get: (t, k) => (k in t ? t[k] : ''), set: (t, k, v) => (t[k] = v, true) });
  const node = {
    id: id || '', style, children: [], dataset: {}, value: '', textContent: '', innerHTML: '', disabled: false,
    width: 300, height: 150, offsetWidth: 100, clientWidth: 100, clientHeight: 100,
    classList: { add() { }, remove() { }, toggle() { }, contains() { return false; } },
    getContext(kind) {
      if (kind === '2d') return ctx2d();
      return {};
    },
    addEventListener(t, f) { const kk = id + ':' + t; if (!listeners.els.has(kk)) listeners.els.set(kk, []); listeners.els.get(kk).push(f); },
    removeEventListener() { }, appendChild(c) { this.children.push(c); return c; }, append(...c) { this.children.push(...c); }, insertBefore(c) { this.children.push(c); },
    removeChild(c) { }, remove() { }, setAttribute(k, v) { this.dataset[k] = v; }, getAttribute(k) { return this.dataset[k]; },
    querySelector(sel) { return el(id + sel); }, querySelectorAll(sel) { return [el(id + sel), el(id + sel + '2')]; }, closest() { return null; },
    getBoundingClientRect() { return { x: 0, y: 0, width: 100, height: 100, left: 0, top: 0, right: 100, bottom: 100 }; },
    focus() { }, blur() { }, click() { const fns = listeners.els.get(id + ':click') || []; fns.forEach(f => f({ target: node, preventDefault() { }, stopPropagation() { } })); },
    requestPointerLock() { }, play() { }, pause() { }, load() { },
    toDataURL() { return 'data:,'; },
  };
  return node;
}
function ctx2d() {
  const c = {
    canvas: { width: 128, height: 128 }, fillStyle: '', strokeStyle: '', lineWidth: 1, font: '', textAlign: '', textBaseline: '', globalAlpha: 1,
    fillRect() { }, strokeRect() { }, clearRect() { }, fillText() { }, strokeText() { }, beginPath() { }, closePath() { }, moveTo() { }, lineTo() { },
    arc() { }, ellipse() { }, rect() { }, roundRect() { }, fill() { }, stroke() { }, save() { }, restore() { }, translate() { }, rotate() { }, scale() { },
    drawImage() { }, createLinearGradient: () => ({ addColorStop() { } }), createRadialGradient: () => ({ addColorStop() { } }),
    createPattern: () => ({}), measureText: t => ({ width: (t || '').length * 7 }), putImageData() { }, getImageData: () => ({ data: new Uint8ClampedArray(4) }),
    setTransform() { }, transform() { }, clip() { }, quadraticCurveTo() { }, bezierCurveTo() { }, setLineDash() { },
  };
  return c;
}
const docEls = new Map();
const document = {
  createElement(tag) { return tag === 'canvas' ? Object.assign(el('canvas-' + Math.random()), { width: 128, height: 128 }) : el('el-' + Math.random()); },
  createElementNS(ns, tag) { return el('svg-' + tag + Math.random()); },
  getElementById(id) { if (!docEls.has(id)) docEls.set(id, el(id)); return docEls.get(id); },
  querySelector(sel) { return el('q' + sel); },
  querySelectorAll(sel) { return [el('qa1'), el('qa2'), el('qa3')]; },
  addEventListener(t, f) { (listeners.window[t] = listeners.window[t] || []).push(f); },
  removeEventListener() { }, body: el('body'), documentElement: el('html'),
  pointerLockElement: null, hidden: false, visibilityState: 'visible',
};
let rafCbs = [];
const win = {
  innerWidth: 1280, innerHeight: 720, devicePixelRatio: 2, performance: { now: () => Date.now() },
  requestAnimationFrame(cb) { rafCbs.push(cb); return rafCbs.length; }, cancelAnimationFrame() { },
  addEventListener(t, f) { (listeners.window[t] = listeners.window[t] || []).push(f); }, removeEventListener() { },
  matchMedia: () => ({ matches: false, addEventListener() { }, addListener() { } }),
  localStorage: {
    _s: {}, getItem(k) { return this._s[k] === undefined ? null : this._s[k]; }, setItem(k, v) { this._s[k] = String(v); },
    removeItem(k) { delete this._s[k]; }, clear() { this._s = {}; },
  },
  setTimeout, clearTimeout, setInterval, clearInterval, console,
  navigator: { vibrate: () => true, userAgent: 'node' },
  location: { reload() { }, href: 'file:///x' },
  document,
  AudioContext: class { constructor() { this.currentTime = 0; this.state = 'running'; this.destination = {}; } createOscillator() { return { frequency: { value: 0, setValueAtTime() { }, exponentialRampToValueAtTime() { }, linearRampToValueAtTime() { } }, type: '', connect() { }, start() { }, stop() { }, onended: null }; } createGain() { return { gain: { value: 0, setValueAtTime() { }, exponentialRampToValueAtTime() { }, linearRampToValueAtTime() { }, cancelScheduledValues() { } }, connect() { } }; } resume() { return Promise.resolve(); } },
};
win.window = win;
win.self = win;
win.globalThis = win;
win.screen = { width: 1280, height: 720 };
win.visualViewport = { width: 1280, height: 720, addEventListener() { } };

// глобали для скрипта
globalThis.window = win;
for (const k of ['innerWidth', 'innerHeight', 'devicePixelRatio', 'requestAnimationFrame', 'cancelAnimationFrame', 'addEventListener', 'removeEventListener', 'matchMedia', 'localStorage', 'setTimeout', 'clearTimeout', 'setInterval', 'clearInterval', 'navigator', 'location', 'document', 'performance', 'AudioContext', 'console']) {
  try { Object.defineProperty(globalThis, k, { value: win[k], writable: true, configurable: true }); }
  catch (e) { try { globalThis[k] = win[k]; } catch (e2) { console.log('skip global ' + k); } }
}
globalThis.THREE = THREE;
globalThis.__listeners = listeners;
globalThis.__docEls = docEls;
globalThis.__raf = () => rafCbs;

// заглушки аддонов three/addons
const addons = {
  EffectComposer: class { constructor() { this.passes = []; } addPass() { } render() { } setSize() { } setPixelRatio() { } },
  RenderPass: class { constructor() { } },
  UnrealBloomPass: class { constructor() { this.strength = 0; this.radius = 0; this.threshold = 0; } },
  OutputPass: class { constructor() { } },
};
globalThis.__addons = addons;

const imports = code.match(/^import[\s\S]*?;$/gm) || [];
let body = code;
for (const imp of imports) body = body.replace(imp, '');
body = body.replace(/import \* as THREE from 'three';?/g, '');
// телеметрия: ловим предметы, которых нет в LOOT_DB
body = body.replace("function lootDef(name) {\n  const d = LOOT_DB[name];",
  "function lootDef(name) {\n  const d = LOOT_DB[name]; if (!d) { (globalThis.__missingLoot = globalThis.__missingLoot || []).push(name); throw new Error('НЕТ В LOOT_DB: ' + name); }");
const HOOK = `
globalThis.__H = { state, player, houses, metroStations, inv, bombs, checkpoints, npcs, cops, openMetro, closeMetro, metroGo,
  openSlots, closeSlots, slotSpinNow, slotFinish, throwBomb, explodeAt, spawnCheckpoint, startEscape, updateEscape, useHeal,
  startGame, resolveAction, crackVault, addToBag, updateFocus, triggerAlarm, busted, die, freeFromJail, saveGame, loadSave,
  refreshSlots, resetToDefaults, applySave, skills, health, LOOT_DB, lootDef, buildShop, buildMetro, updateHUD, tryDoor, openContainer, get shops(){ return SHOP_POOLS; } };
`;
body = body.replace("if (pendingStart) { pendingStart = false; startGame(); }\n}", "if (pendingStart) { pendingStart = false; startGame(); }\n" + HOOK + "\n}");
body = body.replace("function addToBag(item) {\n  if (player.bag.length >= bagCap())",
  "function addToBag(item) {\n  if (!LOOT_DB[item]) { (globalThis.__missingLoot = globalThis.__missingLoot || []).push('bag:' + item); }\n  if (player.bag.length >= bagCap())");

const wrapped = `(function(){
  const THREE = globalThis.THREE;
  const EffectComposer = globalThis.__addons.EffectComposer;
  const RenderPass = globalThis.__addons.RenderPass;
  const UnrealBloomPass = globalThis.__addons.UnrealBloomPass;
  const OutputPass = globalThis.__addons.OutputPass;
  ${body}
})();`;

fs.writeFileSync('/tmp/smoke-run.mjs', 'const x=' + JSON.stringify(wrapped) + ';\n(new Function("return " + x)());\nconsole.log("=== БУТ ЗАВЕРШЁН ===");\n');

try {
  await import('/tmp/smoke-run.mjs');
} catch (e) {
  errors.push('boot: ' + e.message + '\n' + (e.stack || '').split('\n').slice(0, 6).join('\n'));
}

console.log('отсутствующих предметов в LOOT_DB:', (globalThis.__missingLoot || []).length ? [...new Set(globalThis.__missingLoot)].join(', ') : 'нет');
console.log('ошибок загрузки:', errors.length);
if (errors.length) { console.log(errors.join('\n---\n')); process.exit(1); }

// даём bootWorld отработать (setTimeout 80) и заходим в игру
await new Promise(r => setTimeout(r, 250));
const startBtn = docEls.get('btnStart');
if (startBtn) startBtn.click();
const fire = (type, ev) => (listeners.window[type] || []).forEach(f => { try { f(ev); } catch (e) { errors.push(type + ': ' + e.message); } });
let frames = 0, stepErr = null;
try {
  let t = 1000;
  for (let i = 0; i < 900; i++) {
    t += 16;
    globalThis.window.performance.now = () => t;
    if (i === 40) { fire('keydown', { code: 'KeyW', preventDefault() { } }); }
    if (i === 70) { fire('keydown', { code: 'KeyE', preventDefault() { } }); }
    if (i === 120) { fire('keydown', { code: 'KeyG', preventDefault() { } }); fire('keyup', { code: 'KeyG' }); }
    if (i === 160) { fire('keydown', { code: 'Space', preventDefault() { } }); }
    if (i === 200) { fire('keydown', { code: 'KeyM', preventDefault() { } }); }
    if (i === 240) { fire('keydown', { code: 'KeyV', preventDefault() { } }); }
    if (i === 300) { fire('keydown', { code: 'KeyQ', preventDefault() { } }); }
    if (i === 360) { fire('keyup', { code: 'KeyW' }); }
    const cbs = rafCbs.splice(0);
    for (const cb of cbs) { cb(t); frames++; }
  }
} catch (e) { stepErr = e; }
console.log('кадров проиграно:', frames, stepErr ? ('ОШИБКА В ЦИКЛЕ: ' + stepErr.message + '\n' + stepErr.stack.split('\n').slice(0, 5).join('\n')) : '· цикл без ошибок');
// ---------- сценарии новых механик ----------
const H = globalThis.__H;
const clock = { t: 1100 };
async function runFrames(n) {
  for (let i = 0; i < n; i++) {
    clock.t += 16;
    globalThis.window.performance.now = () => clock.t;
    const cbs = rafCbs.splice(0);
    for (const cb of cbs) { try { cb(clock.t); } catch (e) { errors.push('frame: ' + e.message + '\n' + (e.stack || '').split('\n')[1]); } }
    if (i % 8 === 7) await new Promise(r => setTimeout(r, 12));
  }
}
const scenarios = [];
try {
  if (!H) throw new Error('нет хука __H (bootWorld не завершился)');
  scenarios.push('boot: домиков ' + H.houses.length + ', метро ' + H.metroStations.length + ', предметов ' + Object.keys(H.LOOT_DB).length);
  // 1) метро
  const st = H.metroStations[0];
  H.state.money = 5000;
  H.player.pos.set(st.exit.x, 1.6, st.exit.z);
  H.openMetro();
  scenarios.push('metro: overlay открыт, mode=' + H.state.mode);
  H.state.mode = 'play'; H.closeMetro();
  H.metroGo(2);
  scenarios.push('metro: телепорт → (' + Math.round(H.player.pos.x) + ',' + Math.round(H.player.pos.z) + ')');
  await runFrames(30);
  // 2) автомат
  const casino = H.houses.find(h => h.theme === 'casino');
  if (casino && casino.slots) { H.openSlots(casino.slots[0]); for (let k = 0; k < 6; k++) { H.slotSpinNow(); await runFrames(20); } H.closeSlots(); scenarios.push('slots: 6 спинов, деньги ' + Math.round(H.state.money) + ', спинов ' + H.state.slots); }
  else scenarios.push('slots: НЕТ АВТОМАТОВ В КАЗИНО');
  // 3) бомба + взрыв
  H.inv.bomb = 3;
  H.throwBomb();
  await runFrames(220);
  scenarios.push('bomb: брошено, активных ' + H.bombs.length);
  H.explodeAt(H.player.pos.x + 12, H.player.pos.z, 1);
  await runFrames(60);
  scenarios.push('bomb: взрыв обработан, тряски ' + (H.state.mode || 'ok'));
  // 4) блокпосты и розыск
  H.state.heat = 92;
  H.spawnCheckpoint(); H.spawnCheckpoint();
  await runFrames(80);
  scenarios.push('checkpoints: активного ' + H.checkpoints.length);
  // 5) прорыв из хранилища
  H.startEscape();
  await runFrames(200);
  scenarios.push('escape: состояние ' + (H.state.escape ? 'идёт' : 'завершён') + ', репутация ' + H.state.rep);
  // 6) аптечный терминал
  H.health.hp = 40; H.useHeal();
  scenarios.push('heal: hp ' + H.health.hp);
  // 7) тюрьма / смерть / сохранение
  H.busted();
  await runFrames(20);
  H.state.mode = 'play'; H.freeFromJail();
  H.saveGame();
  const sv = H.loadSave(0);
  scenarios.push('save: слот ' + (sv ? '$' + sv.money + ' · инв ' + Object.keys(sv.inv).length + ' полей' : 'ПУСТОЙ'));
  // 8) каждый тип магазина строится без падения
  const kinds = Object.keys(H.shops);
  let built = 0;
  for (const k of kinds) { const x = -60 + (built % 12) * 12, z = -170; try { H.buildShop(x, z, k); built++; } catch (e) { errors.push('buildShop ' + k + ': ' + e.message); } }
  scenarios.push('buildShop: типов построено ' + built + '/' + kinds.length);
} catch (e) { errors.push('scenario: ' + e.message + '\n' + (e.stack || '').split('\n').slice(0, 4).join('\n')); }
console.log('\nСЦЕНАРИИ:');
for (const sc of scenarios) console.log('  · ' + sc);
if (errors.length) { console.log('\nпост-ошибки:\n' + errors.join('\n---\n')); process.exit(1); }
console.log('SMOKE OK');
