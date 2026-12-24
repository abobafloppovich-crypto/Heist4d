// Утилита вета-планирования v2.6: ищет свободные площадки под новые объекты.
// Парсит heist3d.html, собирает прямоугольники зданий + дороги + пути, ищет свободные клетки.
import fs from 'fs';
const src = fs.readFileSync(new URL('../heist3d.html', import.meta.url), 'utf8');

const rects = []; // {x,z,w,d,name}
const add = (x, z, w, d, name) => rects.push({ x, z, w, d, name });

// --- кварталы (core BLOCKS)
const blocksLoop = src.match(/const BLOCKS = (\[[\s\S]*?\]);/);
if (blocksLoop) for (const m of blocksLoop[1].matchAll(/\[\s*(-?-?\d+)\s*,\s*(-?\d+)\s*,\s*'(\w+)'\s*\]/g)) {
  const k = m[3];
  if (k === 'rich') add(+m[1], +m[2], 15, 12, 'block:rich');
  else if (k === 'poor') add(+m[1], +m[2], 11, 9, 'block:poor');
  else add(+m[1], +m[2], 24, 18, 'block:' + k);
}
// --- магазины 24x18
for (const m of src.matchAll(/buildShop\(\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*,\s*'([a-z]+)'\s*\)/g)) {
  add(+m[1], +m[2], 24, 18, 'shop:' + m[3]);
}
// --- дома (rich 15x12 / poor 11x9)
for (const m of src.matchAll(/buildHouse\(\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*,\s*'(\w+)'\s*\)/g)) {
  const rich = m[3] === 'rich';
  add(+m[1], +m[2], rich ? 15 : 11, rich ? 12 : 9, 'house:' + m[3]);
}
// --- квартиры (W 14..19, D 12..16) — берём максимум
for (const m of src.matchAll(/buildApartment\(\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*\)/g)) {
  add(+m[1], +m[2], 20, 17, 'apt');
}
const aptLoop = src.match(/\[ax, az\] of (\[[\s\S]*?\])\)\s*\{/);
if (aptLoop) {
  for (const m of aptLoop[1].matchAll(/(-?\d+),\s*(-?\d+)/g)) add(+m[1], +m[2], 20, 17, 'apt-loop');
} else console.log('!! apt loop не распарсен');
for (const m of src.matchAll(/buildOffice\(\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*\)/g)) add(+m[1], +m[2], 16, 12, 'office');
for (const m of src.matchAll(/buildWarehouse\(\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*\)/g)) add(+m[1], +m[2], 26, 18, 'warehouse');
for (const m of src.matchAll(/buildClub\(\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*\)/g)) add(+m[1], +m[2], 20, 14, 'club');
for (const m of src.matchAll(/buildGas\(\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*\)/g)) {
  const x = +m[1], z = +m[2];
  add(x, z, 22, 22, 'gas-canopy');
  add(x - 9, z + 9, 8, 6, 'gas-kiosk');
}
// --- ручные постройки
add(-120, 0, 26, 18, 'prison');
add(72, 20, 10, 8, 'black-market');
add(-179, 0, 3, 360, 'fence-W'); add(179, 0, 3, 360, 'fence-E');
add(0, -179, 360, 3, 'fence-N'); add(0, 179, 360, 3, 'fence-S');
add(118, 0, 55, 105, 'port');
for (const cx of [108, 124]) for (let z = -40; z <= 40; z += 10) add(cx, z, 7, 3, 'container');
add(18, 14, 5, 5, 'inkas');
// --- пути поездов
add(0, 110, 400, 8, 'track1'); add(0, 100, 400, 8, 'track2');
// --- вокзал/станции если есть
for (const m of src.matchAll(/buildBunkerHatch\(\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*\)/g)) add(+m[1], +m[2], 3, 3, 'hatch');
for (const m of src.matchAll(/makeTV\(\s*(-?[\d.]+)\s*,\s*([\d.-]+)\s*,\s*(-?[\d.]+)/g)) add(+m[1], +m[3], 4, 2, 'tv');

const roads = [];
for (const r of [-90, -30, 30, 90]) { roads.push({ x: 0, z: r, w: 200, d: 11 }); roads.push({ x: r, z: 0, w: 11, d: 200 }); }
roads.push({ x: 120, z: 0, w: 11, d: 115 }, { x: -120, z: 0, w: 60, d: 11 });
const digLoop = src.match(/const spots = \[([^\]]+)\]/);
if (digLoop) for (const p of digLoop[1].matchAll(/(-?\d+),\s*(-?\d+)/g)) add(+p[1], +p[2], 3, 3, 'dig');
const hit = (a, b, pad = 0) => Math.abs(a.x - b.x) < (a.w + b.w) / 2 + pad && Math.abs(a.z - b.z) < (a.d + b.d) / 2 + pad;

const W = 24, D = 18;
const cands = [];
for (let x = -160; x <= 160; x += 10) for (let z = -160; z <= 160; z += 10) {
  const box = { x, z, w: W, d: D };
  if (Math.abs(x) > 172 || Math.abs(z) > 172) continue;
  const badR = rects.find(r => hit(box, r, 2));
  const badRoad = roads.find(r => hit(box, r, 0));
  if (!badR && !badRoad) cands.push({ x, z, near: Math.hypot(x, z) });
}
cands.sort((a, b) => b.near - a.near);
console.log('всего объектов: ' + rects.length + ', свободных площадок 24x18: ' + cands.length);
console.log(cands.slice(0, 60).map(c => `(${c.x},${c.z})`).join(' '));
console.log('\n--- КОНФЛИКТЫ ---');
for (let i = 0; i < rects.length; i++) for (let j = i + 1; j < rects.length; j++) {
  if (hit(rects[i], rects[j], -2)) console.log(rects[i].name + '(' + rects[i].x + ',' + rects[i].z + ') ∩ ' + rects[j].name + '(' + rects[j].x + ',' + rects[j].z + ')');
}
