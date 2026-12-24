// v2.6 планировщик: раскладывает новые объекты без пересечений (жадный максимин).
import fs from 'fs';
const src = fs.readFileSync(new URL('../heist3d.html', import.meta.url), 'utf8');
const rects = [];
const add = (x, z, w, d, name) => rects.push({ x, z, w, d, name });
const blocksLoop = src.match(/const BLOCKS = (\[[\s\S]*?\]);/);
if (blocksLoop) for (const m of blocksLoop[1].matchAll(/\[\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*'(\w+)'\s*\]/g)) {
  const k = m[3];
  if (k === 'rich') add(+m[1], +m[2], 15, 12, 'house:rich');
  else if (k === 'poor') add(+m[1], +m[2], 11, 9, 'house:poor');
  else add(+m[1], +m[2], 24, 18, 'shop:' + k);
}
for (const m of src.matchAll(/buildShop\(\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*,\s*'([a-z]+)'\s*\)/g)) add(+m[1], +m[2], 24, 18, 'shop:' + m[3]);
for (const m of src.matchAll(/buildHouse\(\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*,\s*'(\w+)'\s*\)/g)) { const r = m[3] === 'rich'; add(+m[1], +m[2], r ? 15 : 11, r ? 12 : 9, 'house:' + m[3]); }
for (const m of src.matchAll(/buildApartment\(\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*\)/g)) add(+m[1], +m[2], 20, 17, 'apt');
const aptLoop = src.match(/\[ax, az\] of (\[[\s\S]*?\])\)\s*\{/);
if (aptLoop) for (const m of aptLoop[1].matchAll(/(-?\d+),\s*(-?\d+)/g)) add(+m[1], +m[2], 20, 17, 'apt-loop');
for (const m of src.matchAll(/buildOffice\(\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*\)/g)) add(+m[1], +m[2], 16, 12, 'office');
for (const m of src.matchAll(/buildWarehouse\(\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*\)/g)) add(+m[1], +m[2], 26, 18, 'warehouse');
for (const m of src.matchAll(/buildClub\(\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*\)/g)) add(+m[1], +m[2], 20, 14, 'club');
for (const m of src.matchAll(/buildGas\(\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*\)/g)) { const x = +m[1], z = +m[2]; add(x, z, 22, 22, 'gas'); add(x - 9, z + 9, 8, 6, 'gas-kiosk'); }
for (const m of src.matchAll(/buildMetro\(\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*,/g)) add(+m[1], +m[2], 12, 9, 'metro');
add(-120, 0, 26, 18, 'prison'); add(72, 20, 10, 8, 'market'); add(18, 14, 5, 5, 'inkas');
add(118, 0, 55, 105, 'port');
for (const cx of [108, 124]) for (let z = -40; z <= 40; z += 10) add(cx, z, 7, 3, 'container');
add(0, 110, 400, 8, 'track1'); add(0, 100, 400, 8, 'track2');
add(-179, 0, 3, 360, 'fence-W'); add(179, 0, 3, 360, 'fence-E'); add(0, -179, 360, 3, 'fence-N'); add(0, 179, 360, 3, 'fence-S');
const roads = [];
for (const r of [-90, -30, 30, 90]) { roads.push({ x: 0, z: r, w: 200, d: 15 }); roads.push({ x: r, z: 0, w: 15, d: 200 }); }
roads.push({ x: 120, z: 0, w: 15, d: 118 }, { x: -120, z: 0, w: 62, d: 15 });
const digLoop = src.match(/const spots = \[([^\]]+)\]/);
if (digLoop) for (const p of digLoop[1].matchAll(/(-?\d+),\s*(-?\d+)/g)) add(+p[1], +p[2], 3, 3, 'dig');

const hit = (a, b, pad = 0) => Math.abs(a.x - b.x) < (a.w + b.w) / 2 + pad && Math.abs(a.z - b.z) < (a.d + b.d) / 2 + pad;
const blocked = (box, extra, pad) => rects.some(r => hit(box, r, pad)) || roads.some(r => hit(box, r, 0)) || (extra || []).some(r => hit(box, r, pad));

const WANT = [
  ['mint', 24, 18], ['gallery', 24, 18], ['watches', 24, 18], ['mine', 24, 18],
  ['hospital', 24, 18], ['fish', 24, 18], ['pizza', 24, 18],
  ['autozap(перенос)', 24, 18], ['casino(перенос)', 24, 18],
  ['metro-1', 12, 9], ['metro-2', 12, 9], ['metro-3', 12, 9],
];
const placed = [];
for (const [name, w, d] of WANT) {
  let best = null, bs = -Infinity;
  for (let x = -150; x <= 150; x += 5) for (let z = -150; z <= 150; z += 5) {
    const box = { x, z, w, d };
    if (blocked(box, placed, 3)) continue;
    const spread = placed.length ? Math.min(...placed.map(p => Math.hypot(p.x - x, p.z - z))) : Math.hypot(x, z);
    const score = Math.min(spread, 55) + (Math.abs(x) > 95 || Math.abs(z) > 95 ? 14 : 0) - Math.hypot(x, z) * .02;
    if (score > bs) { bs = score; best = { x, z, name, w, d }; }
  }
  if (!best) { console.log('НЕ КУДА: ' + name); continue; }
  placed.push(best);
}
for (const p of placed) console.log(`${p.name.padEnd(18)} (${p.x}, ${p.z})`);

// диагностика: сколько свободных клеток под 24x18 после размещения
{
  let free = 0; const ex = [];
  for (let x = -150; x <= 150; x += 5) for (let z = -150; z <= 150; z += 5) {
    const box = { x, z, w: 24, d: 18 };
    if (!blocked(box, placed, 3)) { free++; if (ex.length < 12) ex.push(`(${x},${z})`); }
  }
  console.log('свободно под 24x18 после размещения:', free, ex.join(' '));
  for (const r of rects.filter(r => r.name.includes('mint') || r.name.includes('metro'))) console.log('rect', r.name, r.x, r.z);
}
