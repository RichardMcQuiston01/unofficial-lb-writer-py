// Writes tests/fixtures/golden/*.lbrn2: whole projects built with the pinned
// TypeScript package. tests/test_parity.py builds the same scenarios with the
// Python API and compares the bytes.
// Run with: npm --prefix scripts ci && npm --prefix scripts run generate
import { mkdirSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import {
  createLbrn2Project,
  flipYMatrix,
  IDENTITY,
  multiply,
  renderLbrn2File,
  rotation,
  translation,
} from '@richardmcquiston01/unofficial-lb-writer';

// A 1x1 PNG, so the bitmap scenarios embed real image data.
const PNG_1X1 =
  'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==';

// Places a shape whose local coordinates are centered on the origin:
// move to (x, y), rotate, then move to the shape's own center.
const place = (x, y, deg, width, height) =>
  multiply(translation(x, y), multiply(rotation(deg), translation(width / 2, height / 2)));

const scenarios = {
  // README example: one rectangle.
  minimal_rect() {
    const project = createLbrn2Project();
    const cut = project.addCutSetting({ name: 'Cut', type: 'Cut', maxPower: 80, speed: 10 });
    project.addRect(cut, IDENTITY, 20, 10, 0);
    return project.toXml();
  },

  // EXAMPLES.md: a rectangle moved and rotated 45 degrees.
  rotated_rect() {
    const project = createLbrn2Project();
    const engrave = project.addCutSetting({ name: 'Engrave', type: 'Scan', maxPower: 50, speed: 300 });
    project.addRect(engrave, place(50, 25, 45, 20, 10), 20, 10, 0);
    return project.toXml();
  },

  // EXAMPLES.md: an engrave layer and a cut layer.
  multi_layer() {
    const project = createLbrn2Project();
    const engrave = project.addCutSetting({ name: 'Engrave', type: 'Scan', maxPower: 50, speed: 300 });
    const cut = project.addCutSetting({ name: 'Cut', type: 'Cut', maxPower: 80, speed: 10 });
    project.addText(engrave, IDENTITY, 'Hello', 'Arial', 10, { align: 'center' });
    project.addEllipse(cut, IDENTITY, 15, 15);
    return project.toXml();
  },

  // EXAMPLES.md: an embedded bitmap with the default image setting.
  embedded_bitmap() {
    const project = createLbrn2Project();
    const image = project.addImageCutSetting();
    project.addBitmap(image, IDENTITY, 100, 50, PNG_1X1);
    return project.toXml();
  },

  // A name badge laid out in screen coordinates (Y down) and flipped onto
  // the bed (Y up): rounded outline, two holes, two lines of text, a logo.
  name_badge() {
    const bed = flipYMatrix(200);
    const project = createLbrn2Project();
    const engrave = project.addCutSetting({ name: 'Engrave', type: 'Scan', maxPower: 35, speed: 400 });
    const score = project.addCutSetting({ name: 'Score', type: 'Cut', maxPower: 15, speed: 120 });
    const cut = project.addCutSetting({ name: 'Cut', type: 'Cut', maxPower: 90, speed: 8 });
    const at = (x, y) => multiply(bed, translation(x, y));
    project.addRect(cut, at(48, 35.5), 76, 51, 4);
    project.addEllipse(cut, at(16, 16), 2.5, 2.5);
    project.addEllipse(cut, at(80, 16), 2.5, 2.5);
    project.addText(engrave, at(48, 32), 'Jane Smith\nStaff', 'Montserrat', 7.5, {
      align: 'center',
      lineSpacing: 1.2,
    });
    project.addPath(score, at(14, 50), [0, 0, 68, 0]);
    project.addPath(engrave, at(18, 40), [0, 0, 4, -6, 8, 0, 0, 0]);
    return project.toXml();
  },

  // A design rotated 30 degrees on a Y-flipped bed, with a background
  // bitmap and text under a reflected transform, which must un-mirror.
  rotated_mirrored_bitmap() {
    const design = multiply(flipYMatrix(300), multiply(translation(150, 120), rotation(30)));
    const project = createLbrn2Project();
    const photo = project.addImageCutSetting({ name: 'Photo', maxPower: 25, speed: 200, ditherMode: 'jarvis' });
    const engrave = project.addCutSetting({ name: 'Engrave', type: 'Scan', maxPower: 40, speed: 350 });
    project.addBitmap(photo, multiply(design, [1, 0, 0, -1, 0, 0]), 120, 80, PNG_1X1);
    project.addText(engrave, multiply(design, translation(0, 45)), 'Mirrored caption', 'Georgia', 6, {
      align: 'center',
      letterSpacing: 0.3,
    });
    project.addText(engrave, multiply(design, [-1, 0, 0, 1, -50, -45]), 'Left edge', 'Georgia', 4, {
      align: 'left',
    });
    project.addRect(engrave, design, 124, 84, 2);
    return project.toXml();
  },

  // Characters XML must escape, in every place text can appear, and each
  // kind of line break.
  escaping() {
    const project = createLbrn2Project();
    const engrave = project.addCutSetting({ name: 'Fill & "Shade" <fast>', type: 'Scan', maxPower: 45, speed: 500 });
    project.addImageCutSetting({ name: "Tom's <photo>", ditherMode: 'a&b' });
    project.addText(engrave, translation(10, 80), 'Fish & Chips <\u00a34.50>', 'Font "Q" & Co', 5);
    project.addText(engrave, translation(10, 60), "Line 1\r\nLine 2\rLine 3\nIt's done", 'Arial', 4, {
      align: 'right',
    });
    project.addText(engrave, translation(10, 40), 'Caf\u00e9 \u2615 \u{1F600} \u4e2d\u6587', 'Noto Sans', 6);
    return project.toXml();
  },

  // A five-point star from sine and cosine, scaled, and a closed polygon.
  star_path() {
    const points = [];
    for (let i = 0; i <= 10; i += 1) {
      const radius = i % 2 === 0 ? 20 : 8;
      const angle = (i * Math.PI) / 5 - Math.PI / 2;
      points.push(radius * Math.cos(angle), radius * Math.sin(angle));
    }
    const project = createLbrn2Project();
    const cut = project.addCutSetting({ name: 'Cut', type: 'Cut', maxPower: 75, speed: 12 });
    project.addPath(cut, multiply(translation(60, 60), [1.5, 0, 0, 1.5, 0, 0]), points);
    project.addPath(cut, multiply(translation(120, 60), rotation(-12.5)), [0, 0, 30, 0, 30, 15, 15, 25, 0, 15, 0, 0]);
    return project.toXml();
  },

  // Numbers that JavaScript writes in unusual ways: binary fractions,
  // exponents, ties at the fifth decimal and values that round to zero.
  number_edges() {
    const project = createLbrn2Project();
    const odd = project.addCutSetting({ name: 'Odd', type: 'Scan', maxPower: 0.1 + 0.2, speed: 1e-7 });
    const big = project.addCutSetting({ name: 'Big', type: 'Cut', maxPower: 100, speed: 1e21 });
    project.addRect(odd, [1, 0, 0, 1, 1.000005, -0.000004], 0.015625, 2.675, 1e-6);
    project.addEllipse(big, translation(123456789.123456, -1e15), 1 / 3, 2 / 3);
    project.addPath(odd, [0.5, 0, 0, 0.5, -0, 0], [1.005, -1.005, 2.5e-5, -7.5e-5, 1e20, 1e21]);
    return project.toXml();
  },

  // Image settings: defaults, each field set, and several dither modes.
  image_settings() {
    const project = createLbrn2Project();
    const indexes = [
      project.addImageCutSetting(),
      project.addImageCutSetting({ name: 'Grayscale', ditherMode: 'grayscale' }),
      project.addImageCutSetting({ maxPower: 60.5 }),
      project.addImageCutSetting({ speed: 1500 }),
      project.addImageCutSetting({ name: 'Threshold', maxPower: 30, speed: 800, ditherMode: 'threshold' }),
    ];
    indexes.forEach((index, i) => project.addBitmap(index, translation(30 * i, 0), 25, 25, PNG_1X1));
    return project.toXml();
  },

  // A template with {{token}} placeholders, saved as built.
  template() {
    return buildTemplate();
  },

  // The same template, filled in: one value given, one default used and
  // one token left as it is.
  template_filled() {
    return renderLbrn2File(
      buildTemplate(),
      [{ token: 'FirstName', defaultValue: 'Guest' }, { token: 'LastName' }, { token: 'Event', defaultValue: 'Open Day' }],
      { LastName: "O'Brien" }
    );
  },

  // A project with nothing in it.
  empty() {
    return createLbrn2Project().toXml();
  },
};

function buildTemplate() {
  const project = createLbrn2Project();
  const engrave = project.addCutSetting({ name: 'Engrave', type: 'Scan', maxPower: 30, speed: 300 });
  project.addText(engrave, translation(40, 30), '{{FirstName}} {{LastName}}', 'Arial', 8, { align: 'center' });
  project.addText(engrave, translation(40, 20), 'Welcome to {{Event}}\n{{Date}}', 'Arial', 5, { align: 'center' });
  return project.toXml();
}

const goldenDir = fileURLToPath(new URL('../tests/fixtures/golden/', import.meta.url));
mkdirSync(goldenDir, { recursive: true });
// Remove old files first, so a renamed or deleted scenario leaves nothing behind.
for (const file of readdirSync(goldenDir)) {
  if (file.endsWith('.lbrn2')) rmSync(`${goldenDir}${file}`);
}
for (const [name, build] of Object.entries(scenarios)) {
  writeFileSync(`${goldenDir}${name}.lbrn2`, build());
}
console.log(`golden: ${Object.keys(scenarios).length} scenarios`);
