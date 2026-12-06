import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { resolve } from 'node:path';

const data = JSON.parse(await readFile('public/data/campus.json', 'utf8'));
const config = JSON.parse(await readFile('vercel.json', 'utf8'));
assert.equal(config.outputDirectory, 'public');
assert.equal(new Set(data.places.map(p => p.id)).size, data.places.length);
const categories = new Set(['Études', 'Services', 'Vie étudiante', 'Espaces verts']);
for (const place of data.places) {
  assert.ok(categories.has(place.category), place.category);
  assert.ok(place.lat >= data.bounds[0][0] && place.lat <= data.bounds[1][0], place.name);
  assert.ok(place.lon >= data.bounds[0][1] && place.lon <= data.bounds[1][1], place.name);
  assert.match(place.source, /^https:\/\/www\.openstreetmap\.org\/node\/\d+$/);
}
const html = await readFile('public/index.html', 'utf8');
for (const [, asset] of html.matchAll(/(?:src|href)="(\/[^"#]+)"/g)) {
  if (asset === '/') continue;
  await readFile(resolve('public', asset.slice(1)));
}
assert.ok(!html.includes('cdn/6'));
console.log(`Verified ${data.places.length} places, ${data.geometry.features.length} outlines, public assets and deployment boundary.`);
