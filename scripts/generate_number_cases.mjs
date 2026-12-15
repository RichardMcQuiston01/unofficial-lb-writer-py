// Writes tests/fixtures/number_cases.json from the pinned TypeScript package,
// so the Python port is checked against the real output, not a copy of it.
// Run with: npm --prefix scripts ci && npm --prefix scripts run generate
import { writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import {
  escapeXml,
  fmt,
  multiply,
  rotation,
  translation,
  xform,
} from '@richardmcquiston01/unofficial-lb-writer';

const fmtInputs = [
  // Plain values and trailing-zero trimming.
  0, 1, -1, 20, 1.5, 0.1, 0.2, 0.30000000000000004, 1 / 3, -1 / 3, 2 / 3,
  Math.PI, -Math.PI, Math.E, 123.456789, -123.456789, 1e-5, -1e-5,
  // Exact binary ties at the fifth decimal: JS rounds away from zero.
  0.015625, -0.015625, 0.000015625, 1.015625, 2.5e-5, 7.5e-5, 0.140625,
  1.000005, 1.000015, 2.675, 1.005,
  // Values that round to zero, including negative zero.
  -0, 4e-6, -4e-6, 5e-6, -5e-6, 1e-7, -1e-7, 1e-300,
  // Large values, including where JS switches to exponent notation.
  1e15, 123456789.123456, 2 ** 53, 2 ** 53 + 2, 1e20, 123456789012345.12345,
  999999999999999999999, 1e21, -1e21, 1.5e22, 1e300,
];
// Pseudo-random values with a fixed seed, so the file is reproducible.
let seed = 42;
const random = () => {
  seed = (seed * 1103515245 + 12345) % 2 ** 31;
  return seed / 2 ** 31;
};
for (let i = 0; i < 200; i += 1) {
  const magnitude = 10 ** Math.floor(random() * 8 - 3);
  fmtInputs.push((random() - 0.5) * magnitude);
}

const rotationDegrees = [];
for (let deg = -360; deg <= 720; deg += 1) rotationDegrees.push(deg);
rotationDegrees.push(0.5, 12.25, 33.333, -45.5, 1e-9, 89.99999);

const escapeInputs = [
  '',
  'plain',
  'Tom & "Jerry"',
  "it's <b>bold</b>",
  'First\nSecond',
  'First\r\nSecond',
  'First\rSecond',
  'a\n\n\r\r\n\nb',
  '&amp; already escaped',
  'tab\there',
  'café \u{1F600} 中文',
];

const cases = {
  generatedFrom: '@richardmcquiston01/unofficial-lb-writer@0.2.4',
  // JSON has no -0, so inputs are written with String(); Python reads them
  // back with float(), which keeps "-0" as negative zero.
  fmt: fmtInputs.map((input) => ({ input: Object.is(input, -0) ? '-0' : String(input), output: fmt(input) })),
  rotation: rotationDegrees.map((deg) => ({ deg, xform: xform(rotation(deg)) })),
  composed: rotationDegrees
    .filter((deg) => deg % 15 === 0 || !Number.isInteger(deg))
    .map((deg) => ({
      deg,
      xform: xform(multiply(translation(50, 25), multiply(rotation(deg), translation(10, 5)))),
    })),
  escapeXml: escapeInputs.map((input) => ({ input, output: escapeXml(input) })),
};

const target = fileURLToPath(new URL('../tests/fixtures/number_cases.json', import.meta.url));
writeFileSync(target, `${JSON.stringify(cases, null, 2)}\n`);
console.log(`Wrote ${cases.fmt.length} fmt, ${cases.rotation.length} rotation, ${cases.composed.length} composed and ${cases.escapeXml.length} escapeXml cases to ${target}`);
