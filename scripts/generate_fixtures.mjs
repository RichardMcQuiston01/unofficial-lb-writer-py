// Writes tests/fixtures/*.json from the pinned TypeScript package,
// so the Python port is checked against the real output, not a copy of it.
// Run with: npm --prefix scripts ci && npm --prefix scripts run generate
import { writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import {
  bitmapShape,
  createLbrn2Project,
  ellipseShape,
  escapeXml,
  flipYMatrix,
  fmt,
  IDENTITY,
  multiply,
  pathShape,
  rectShape,
  rotation,
  textShape,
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

const writeFixture = (name, data) => {
  const target = fileURLToPath(new URL(`../tests/fixtures/${name}`, import.meta.url));
  writeFileSync(target, `${JSON.stringify(data, null, 2)}\n`);
  return target;
};

writeFixture('number_cases.json', cases);
console.log(`number_cases.json: ${cases.fmt.length} fmt, ${cases.rotation.length} rotation, ${cases.composed.length} composed, ${cases.escapeXml.length} escapeXml`);

// Shapes: every serializer under matrices that move, rotate, reflect
// (determinant < 0, which text and bitmaps must un-mirror) and combine them.
// Matrices are written as JSON numbers, which round-trip exactly.
const matrices = {
  identity: IDENTITY,
  translated: translation(12.5, 7),
  rotated: rotation(33),
  reflected: [1, 0, 0, -1, 50, 40],
  flippedRotated: multiply(flipYMatrix(100), multiply(translation(20, 30), rotation(-27.5))),
  scaledReflected: [2, 0, 0.5, -1.5, -3.25, 8],
};
const textInputs = [
  { text: 'Hello', font: 'Arial', size: 8, options: undefined },
  { text: 'Tom & "Jerry"\nline 2', font: 'Times New Roman', size: 8.5, options: { letterSpacing: 0.25, lineSpacing: 1, align: 'center' } },
  { text: "it's <right>", font: 'Font "Q" & Co', size: 12.345678, options: { align: 'right' } },
  { text: 'Left', font: 'Arial', size: 3, options: { align: 'left', letterSpacing: -0.5 } },
];
const shapeCases = [];
for (const [matrixName, m] of Object.entries(matrices)) {
  shapeCases.push({ shape: 'rect', matrix: matrixName, m, cutIndex: 0, args: [20, 10, 2.5], output: rectShape(0, m, 20, 10, 2.5) });
  shapeCases.push({ shape: 'rect', matrix: matrixName, m, cutIndex: 7, args: [0.333333, 1e-6, 0], output: rectShape(7, m, 0.333333, 1e-6, 0) });
  shapeCases.push({ shape: 'ellipse', matrix: matrixName, m, cutIndex: 1, args: [10, 5], output: ellipseShape(1, m, 10, 5) });
  const points = [0, 0, 20, 0, 20, 10.25, 0, 10, -1.5, 3.33333333];
  shapeCases.push({ shape: 'path', matrix: matrixName, m, cutIndex: 2, args: [points], output: pathShape(2, m, points) });
  shapeCases.push({ shape: 'path', matrix: matrixName, m, cutIndex: 2, args: [[]], output: pathShape(2, m, []) });
  shapeCases.push({ shape: 'path', matrix: matrixName, m, cutIndex: 2, args: [[5, 5]], output: pathShape(2, m, [5, 5]) });
  for (const { text, font, size, options } of textInputs) {
    shapeCases.push({ shape: 'text', matrix: matrixName, m, cutIndex: 3, args: [text, font, size], options: options ?? null, output: textShape(3, m, text, font, size, options) });
  }
  shapeCases.push({ shape: 'bitmap', matrix: matrixName, m, cutIndex: 4, args: [100, 50, 'iVBORw0KGgo='], output: bitmapShape(4, m, 100, 50, 'iVBORw0KGgo=') });
}

// A whole project, built step by step; Python replays the same steps.
const projectSteps = [
  ['addCutSetting', { name: 'Engrave & "fill"', type: 'Scan', maxPower: 50.5, speed: 300 }],
  ['addCutSetting', { name: 'Cut', type: 'Cut', maxPower: 80, speed: 10 }],
  ['addImageCutSetting', null],
  ['addImageCutSetting', { name: 'Photo', maxPower: 35, speed: 250.75, ditherMode: 'jarvis' }],
  ['addRect', [1, multiply(translation(50, 25), rotation(45)), 20, 10, 1]],
  ['addEllipse', [1, translation(10, 10), 4, 4]],
  ['addPath', [0, flipYMatrix(100), [0, 0, 10, 0, 10, 10]]],
  ['addText', [0, [1, 0, 0, -1, 50, 90], 'Name: {{FirstName}}\nDate', 'Arial', 6, { align: 'center', lineSpacing: 0.5 }]],
  ['addBitmap', [2, [1, 0, 0, -1, 50, 50], 100, 100, 'AAAA']],
];
const project = createLbrn2Project();
for (const [method, arg] of projectSteps) {
  if (Array.isArray(arg)) project[method](...arg);
  else if (arg === null) project[method]();
  else project[method](arg);
}
const emptyProject = createLbrn2Project().toXml();

writeFixture('shape_cases.json', {
  generatedFrom: cases.generatedFrom,
  shapes: shapeCases,
  project: { steps: projectSteps, xml: project.toXml() },
  emptyProject,
});
console.log(`shape_cases.json: ${shapeCases.length} shapes, ${projectSteps.length} project steps`);
