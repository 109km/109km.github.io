// Original OutlierOS square-pixel mascot ("Pip") — 16x12 shared pixel grid
// Palette anchored to OutlierOS brand: Electric Cyan (#06B6D4 / #22D3EE), Signal Orange (#F97316), Deep Slate (#0F172A)

export const PX = 6; // bold, unmistakable square pixel size (96x72 logical px)

const PAL = {
  '.': null,
  'K': '#0F172A', // deep outline / chassis shadow
  'S': '#1E293B', // chassis mid-slate
  'C': '#06B6D4', // OutlierOS electric cyan
  'L': '#22D3EE', // bright cyan highlight
  'H': '#A5F3FC', // specular cyan
  'V': '#0B1324', // CRT visor dark glass
  'E': '#67E8F9', // glowing cyan eye
  'W': '#FFFFFF', // pure white eye sparkle / highlight
  'O': '#F97316', // Signal Orange breakout arrow tuft
  'A': '#FB923C', // warm orange highlight
  'Y': '#FACC15', // pencil yellow
  'P': '#FB7185', // heart / blush coral
  'G': '#22C55E', // success green
  'R': '#EF4444', // alert red
  'D': '#94A3B8', // dust / neutral light gray
};

// Base 16x12 body (rows 0..11)
// Top orange breakout-arrow tuft (rows 0..2), cyan-rimmed chassis (rows 3..9), feet (rows 10..11)
const BODY_IDLE = [
  '........OO......',
  '.......OOAO.....',
  '........OO......',
  '....KKKKKKKK....',
  '...KHHHHHHHHK...',
  '..KCLVVVVVVLCK..',
  '..KCVVVVVVVVCK..',
  '..KCVVVVVVVVCK..',
  '..KCCVVVVVVCCK..',
  '...KCCCCCCCCK...',
  '....KK....KK....',
  '....KK....KK....',
];

const BODY_WALK_A = [
  '........OO......',
  '.......OOAO.....',
  '........OO......',
  '....KKKKKKKK....',
  '...KHHHHHHHHK...',
  '..KCLVVVVVVLCK..',
  '..KCVVVVVVVVCK..',
  '..KCVVVVVVVVCK..',
  '..KCCVVVVVVCCK..',
  '...KCCCCCCCCK...',
  '...KK......KK...',
  '..KK............',
];

const BODY_WALK_B = [
  '........OO......',
  '.......OOAO.....',
  '........OO......',
  '....KKKKKKKK....',
  '...KHHHHHHHHK...',
  '..KCLVVVVVVLCK..',
  '..KCVVVVVVVVCK..',
  '..KCVVVVVVVVCK..',
  '..KCCVVVVVVCCK..',
  '...KCCCCCCCCK...',
  '.....KK..KK.....',
  '..........KK....',
];

const BODY_JUMP = [
  '........OO......',
  '.......OOAO.....',
  '........OO......',
  '....KKKKKKKK....',
  '...KHHHHHHHHK...',
  '..KCLVVVVVVLCK..',
  '..KCVVVVVVVVCK..',
  '..KCVVVVVVVVCK..',
  '..KCCVVVVVVCCK..',
  '...KCCCCCCCCK...',
  '...KK......KK...',
  '................',
];

const BODY_SLEEP = [
  '................',
  '................',
  '........OO......',
  '.......OOAO.....',
  '...KKKKKKKKKK...',
  '..KHHHHHHHHHHK..',
  '.KCLVVVVVVVVLCK.',
  '.KCVVVVVVVVVVCK.',
  '.KCCVVVVVVVVCCK.',
  '..KCCCCCCCCCCK..',
  '..KKKKKKKKKKKK..',
  '................',
];

// Eye overlays on visor (columns 5..10, rows 6..7)
function eyePixels(eyes, sleep = false) {
  if (sleep) {
    return [
      [5, 7, 'C'], [6, 7, 'C'],
      [9, 7, 'C'], [10, 7, 'C'],
    ];
  }
  switch (eyes) {
    case 'l':
      return [[5, 6, 'W'], [5, 7, 'E'], [8, 6, 'W'], [8, 7, 'E']];
    case 'r':
      return [[7, 6, 'W'], [7, 7, 'E'], [10, 6, 'W'], [10, 7, 'E']];
    case 'u':
      return [[6, 5, 'W'], [6, 6, 'E'], [9, 5, 'W'], [9, 6, 'E']];
    case 'd':
      return [[6, 7, 'E'], [6, 8, 'C'], [9, 7, 'E'], [9, 8, 'C']];
    case 'wide':
      return [
        [5, 6, 'W'], [6, 6, 'W'], [5, 7, 'E'], [6, 7, 'E'],
        [9, 6, 'W'], [10, 6, 'W'], [9, 7, 'E'], [10, 7, 'E'],
      ];
    case 'happy':
      return [
        [5, 7, 'E'], [6, 6, 'W'], [7, 7, 'E'],
        [9, 7, 'E'], [10, 6, 'W'], [11, 7, 'E'],
      ];
    case 'shut':
    case 'blink':
      return [[5, 7, 'E'], [6, 7, 'E'], [9, 7, 'E'], [10, 7, 'E']];
    case 'n':
    default:
      return [[6, 6, 'W'], [6, 7, 'E'], [9, 6, 'W'], [9, 7, 'E']];
  }
}

// Arm overlays (left col 1, right col 14)
function armPixels(arms, sleep = false) {
  if (sleep) return [];
  switch (arms) {
    case 'up':
      return [
        [1, 5, 'K'], [1, 6, 'C'], [0, 4, 'L'], [1, 4, 'O'],
        [14, 5, 'K'], [14, 6, 'C'], [15, 4, 'L'], [14, 4, 'O'],
      ];
    case 'wave':
      return [
        [1, 7, 'K'], [1, 8, 'C'],
        [14, 5, 'K'], [15, 4, 'L'], [15, 3, 'O'],
      ];
    case 'pencil':
      return [
        [1, 7, 'K'], [1, 8, 'C'],
        [14, 7, 'K'], [15, 6, 'Y'], [16, 5, 'Y'], [17, 4, 'O'],
      ];
    case 'down':
    default:
      return [
        [1, 7, 'K'], [1, 8, 'C'],
        [14, 7, 'K'], [14, 8, 'C'],
      ];
  }
}

// Pixel props rendered on the same shared pixel grid relative to mascot origin
const PROPS = {
  alert: [
    'OO',
    'OO',
    'OO',
    '..',
    'OO',
  ],
  check: [
    '....GG',
    '...GG.',
    'G.GG..',
    'GGG...',
    '.G....',
  ],
  heart: [
    '.P.P.',
    'PPPPP',
    'PPPPP',
    '.PPP.',
    '..P..',
  ],
  sparkle: [
    '..W..',
    '.WHW.',
    'WHLHW',
    '.WHW.',
    '..W..',
  ],
  zzz: [
    'CCC..',
    '..C..',
    '.C...',
    'CCC..',
  ],
  bolt: [
    '..OO',
    '.OA.',
    'OOO.',
    '.O..',
    'O...',
  ],
};

function gridToRects(rows, ox = 0, oy = 0) {
  let out = '';
  for (let y = 0; y < rows.length; y++) {
    const row = rows[y];
    for (let x = 0; x < row.length; x++) {
      const col = PAL[row[x]];
      if (col) {
        out += `<rect x="${(ox + x) * PX}" y="${(oy + y) * PX}" width="${PX}" height="${PX}" fill="${col}"/>`;
      }
    }
  }
  return out;
}

/**
 * Render Pip as a crisp SVG string anchored bottom-center at (0, 0) in local coords.
 * @param {object} p - { pose, eyes, arms, prop, propPhase, facing, sx, sy, dust }
 */
export function renderMascotSVG(p) {
  const {
    pose = 'idle',
    eyes = 'n',
    arms = 'down',
    prop = null,
    propPhase = 0,
    facing = 1,
    sx = 1,
    sy = 1,
    dust = 0, // 0..1 progress of landing dust puff
  } = p;

  const isSleep = pose === 'sleep';
  const body =
    pose === 'walkA' ? BODY_WALK_A :
    pose === 'walkB' ? BODY_WALK_B :
    pose === 'jump'  ? BODY_JUMP :
    isSleep          ? BODY_SLEEP :
                       BODY_IDLE;

  let rects = gridToRects(body, 0, 0);
  for (const [x, y, c] of eyePixels(eyes, isSleep)) {
    rects += `<rect x="${x * PX}" y="${y * PX}" width="${PX}" height="${PX}" fill="${PAL[c]}"/>`;
  }
  for (const [x, y, c] of armPixels(arms, isSleep)) {
    rects += `<rect x="${x * PX}" y="${y * PX}" width="${PX}" height="${PX}" fill="${PAL[c]}"/>`;
  }

  let propSvg = '';
  if (prop && PROPS[prop]) {
    const bob = Math.round(Math.sin(propPhase * Math.PI * 2) * 1.2) * PX;
    const py = prop === 'zzz' ? -6 * PX - Math.round((propPhase % 1) * 4) * PX : -7 * PX + bob;
    const px = prop === 'zzz' ? 12 * PX + Math.round((propPhase % 1) * 2) * PX : 11 * PX;
    const op = prop === 'zzz' ? Math.max(0, 1 - (propPhase % 1) * 0.9) : 1;
    propSvg = `<g transform="translate(${px}, ${py})" opacity="${op.toFixed(2)}">${gridToRects(PROPS[prop], 0, 0)}</g>`;
  }

  let dustSvg = '';
  if (dust > 0.01 && dust < 0.99) {
    const spread = Math.round(dust * 5) * PX;
    const lift = Math.round(Math.sin(dust * Math.PI) * 2) * PX;
    const op = Math.max(0, 1 - dust).toFixed(2);
    dustSvg = `<g opacity="${op}">
      <rect x="${(2 * PX) - spread}" y="${11 * PX - lift}" width="${PX}" height="${PX}" fill="#94A3B8"/>
      <rect x="${(1 * PX) - spread}" y="${10 * PX - lift}" width="${PX}" height="${PX}" fill="#CBD5E1"/>
      <rect x="${(13 * PX) + spread}" y="${11 * PX - lift}" width="${PX}" height="${PX}" fill="#94A3B8"/>
      <rect x="${(14 * PX) + spread}" y="${10 * PX - lift}" width="${PX}" height="${PX}" fill="#CBD5E1"/>
    </g>`;
  }

  // W=64 (16*4), H=48 (12*4). Anchor at bottom-center (32, 48).
  const w = 16 * PX;
  const h = 12 * PX;
  const flip = facing < 0 ? -1 : 1;

  return `<svg width="${w}" height="${h}" viewBox="-16 -36 ${w + 32} ${h + 40}" style="overflow:visible;shape-rendering:crispEdges;display:block">
    ${dustSvg}
    <g transform="translate(${w / 2}, ${h}) scale(${(flip * sx).toFixed(3)}, ${sy.toFixed(3)}) translate(${-w / 2}, ${-h})">
      ${rects}
    </g>
    ${propSvg}
  </svg>`;
}

/**
 * Compute jump arc, anticipation crouch, take-off stretch, landing damped bounce, and dust.
 * Returns { dx, dy, sx, sy, pose, dust } given local jump progress u in [0..1] over total dur.
 */
export function jumpPhysics(t, t0, dur, x0, y0, x1, y1, arcH = 56) {
  const prep = Math.min(0.14, dur * 0.22);
  const land = Math.min(0.16, dur * 0.24);
  const air = Math.max(0.12, dur - prep - land);
  const dt = t - t0;

  if (dt < 0) return { x: x0, y: y0, sx: 1, sy: 1, pose: 'idle', dust: 0 };
  if (dt < prep) {
    const p = dt / prep;
    const sq = Math.sin(p * Math.PI * 0.5) * 0.26;
    return { x: x0, y: y0, sx: 1 + sq * 0.75, sy: 1 - sq, pose: 'idle', dust: 0 };
  }
  if (dt < prep + air) {
    const u = (dt - prep) / air;
    const x = x0 + (x1 - x0) * u;
    const baseY = y0 + (y1 - y0) * u;
    const y = baseY - 4 * arcH * u * (1 - u);
    const stretch = (1 - Math.abs(2 * u - 1)) < 0.28 ? 0.16 : 0.06;
    return { x, y, sx: 1 - stretch * 0.5, sy: 1 + stretch, pose: 'jump', dust: 0 };
  }
  if (dt < dur) {
    const l = (dt - prep - air) / land;
    const damp = Math.exp(-l * 5.2) * Math.cos(l * Math.PI * 2.2);
    const sq = 0.26 * Math.max(0, damp);
    return { x: x1, y: y1, sx: 1 + sq * 0.85, sy: 1 - sq, pose: 'idle', dust: Math.min(1, l * 1.4) };
  }
  return { x: x1, y: y1, sx: 1, sy: 1, pose: 'idle', dust: 0 };
}

/**
 * Beat-synced idle breathing + irregular blinking (108 BPM default).
 */
export function idleMotion(t, bpm = 108) {
  const beat = (t * bpm) / 60;
  const frac = beat - Math.floor(beat);
  const pulse = Math.exp(-frac * 7.5) * 0.045;
  // Irregular deterministic blink every ~3.2s..4.8s
  const slot = Math.floor(t / 3.7);
  const offset = ((Math.sin(slot * 12.9898) * 43758.5453) % 1 + 1) % 1;
  const blinkAt = slot * 3.7 + 1.1 + offset * 1.9;
  const blinking = Math.abs(t - blinkAt) < 0.075;
  return { sx: 1 + pulse * 0.7, sy: 1 - pulse, blinking };
}
