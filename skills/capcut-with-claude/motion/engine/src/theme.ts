import {Easing, interpolate, spring, staticFile} from 'remotion';
import {loadFont} from '@remotion/fonts';

// Fonts are copied into the project's public/fonts folder by editor.py, so renders work offline.
const F: [string, string, string, 'normal' | 'italic'][] = [
  ['Inter', 'inter-400.woff2', '400', 'normal'], ['Inter', 'inter-800.woff2', '800', 'normal'],
  ['Playfair Display', 'playfair-400i.woff2', '400', 'italic'], ['Playfair Display', 'playfair-900i.woff2', '900', 'italic'],
  ['Anton', 'anton-400.woff2', '400', 'normal'], ['Caveat', 'caveat-700.woff2', '700', 'normal'],
  ['JetBrains Mono', 'mono-400.woff2', '400', 'normal'],
];
F.forEach(([family, file, weight, style]) => loadFont({family, url: staticFile('fonts/' + file), weight, style}));

export type Face = {fontFamily: string; fontWeight: number; fontStyle?: string; textTransform?: any; letterSpacing?: string};
export type Look = {name: string; dark: boolean; glow: boolean; bg: string; ink: string; soft: string; accent: string; accent2: string;
  card: string; cardInk: string; small: Face; key: Face; note: Face; finish: string; backdrop: string; shade?: boolean};

const sans4: Face = {fontFamily: 'Inter', fontWeight: 400, letterSpacing: '-0.035em'};
const sans8: Face = {fontFamily: 'Inter', fontWeight: 800, letterSpacing: '-0.05em'};
const serif4: Face = {fontFamily: 'Playfair Display', fontWeight: 400, fontStyle: 'italic', letterSpacing: '-0.03em'};
const serif9: Face = {fontFamily: 'Playfair Display', fontWeight: 900, fontStyle: 'italic', letterSpacing: '-0.035em'};
const hand: Face = {fontFamily: 'Caveat', fontWeight: 700};

const LOOKS: Record<string, Look> = {
  soft: {name: 'soft', dark: false, glow: false, bg: '#E8EAEE', ink: '#14161B', soft: '#6A707C', accent: '#FF3B30', accent2: '#14161B',
    card: '#FFFFFF', cardInk: '#14161B', small: sans4, key: sans8, note: sans4, finish: 'accent', backdrop: 'softgrid'},
  clean: {name: 'clean', dark: false, glow: false, bg: '#F4F4F2', ink: '#1B1B1D', soft: '#77777C', accent: '#D8603F', accent2: '#2B2B2E',
    card: '#FFFFFF', cardInk: '#1B1B1D', small: sans4, key: sans8, note: sans4, finish: 'silver', backdrop: 'grid'},
  redblack: {name: 'redblack', dark: true, glow: true, bg: '#0B0B0C', ink: '#FFFFFF', soft: '#A3A3A8', accent: '#FF2323', accent2: '#FFFFFF',
    card: '#17171A', cardInk: '#FFFFFF', small: {...sans4}, key: {...sans8}, note: {...sans4, fontStyle: 'italic'}, finish: 'dark', backdrop: 'arcs'},
  editorial: {name: 'editorial', dark: false, glow: false, bg: '#FCFBFA', ink: '#232226', soft: '#8B8890', accent: '#6A1BB0', accent2: '#C8F05A',
    card: '#FFFFFF', cardInk: '#232226', small: serif4, key: serif9, note: serif4, finish: 'accent', backdrop: 'grid'},
  collage: {name: 'collage', dark: false, glow: false, bg: '#F4F1E6', ink: '#17224F', soft: '#6A6F88', accent: '#E0567E', accent2: '#F7C548',
    card: '#FFFDF6', cardInk: '#17224F', small: hand, key: {fontFamily: 'Anton', fontWeight: 400, letterSpacing: '0'}, note: hand, finish: 'clay', backdrop: 'paper'},
  cinema: {name: 'cinema', dark: true, glow: true, bg: '#1A1008', ink: '#FFF4DE', soft: '#CDB893', accent: '#FFC96B', accent2: '#FFF4DE',
    card: '#2A1C10', cardInk: '#FFF4DE', small: serif4, key: {...sans8, letterSpacing: '-0.02em', textTransform: 'uppercase'}, note: serif4, finish: 'gold', backdrop: 'bokeh'},
  whiteboard: {name: 'whiteboard', dark: false, glow: false, bg: '#FBFAF6', ink: '#1C1C20', soft: '#7C7A75', accent: '#F2542D', accent2: '#1C1C20',
    card: '#FFFFFF', cardInk: '#1C1C20', small: hand, key: {fontFamily: 'Anton', fontWeight: 400, letterSpacing: '0.005em'}, note: hand, finish: 'clay', backdrop: 'dots'},
  neon: {name: 'neon', dark: true, glow: true, bg: '#0A0820', ink: '#F4F1FF', soft: '#A79FD6', accent: '#8B5CFF', accent2: '#33E1C8',
    card: '#17133A', cardInk: '#F4F1FF', small: sans4, key: sans8, note: hand, finish: 'accent', backdrop: 'rain'},
  mint: {name: 'mint', dark: false, glow: false, bg: '#DDF3E8', ink: '#0E3B2E', soft: '#4F7E6E', accent: '#0B8F63', accent2: '#FFB84D',
    card: '#FFFFFF', cardInk: '#0E3B2E', small: serif4, key: sans8, note: hand, finish: 'silver', backdrop: 'dots'},
  studio: {name: 'studio', dark: true, glow: false, bg: '#101216', ink: '#F3F4F6', soft: '#9AA0AB', accent: '#4F8CFF', accent2: '#F3F4F6',
    card: '#1D2027', cardInk: '#F3F4F6', small: sans4, key: sans8, note: sans4, finish: 'silver', backdrop: 'glow'},
  atlas: {name: 'atlas', dark: false, glow: false, bg: '#86BDB3', ink: '#0F2A33', soft: '#35565C', accent: '#C3222C', accent2: '#F6E7BE',
    card: '#F3EBD3', cardInk: '#0F2A33', small: hand, key: {fontFamily: 'Anton', fontWeight: 400, letterSpacing: '0.01em'}, note: hand, finish: 'gold', backdrop: 'gridlit'},
};
const TINTS: Record<string, Partial<Look>> = {
  blue: {bg: '#030A24', accent: '#3D8BFF', soft: '#9DB7E8', ink: '#F2F6FF', card: '#0B1A44', cardInk: '#F2F6FF', finish: 'silver'},
  magenta: {bg: '#1B0419', accent: '#FF62C0', soft: '#DDA5CB', ink: '#FFFFFF', card: '#33092E', cardInk: '#FFFFFF', finish: 'accent'},
  green: {bg: '#04160E', accent: '#2BE38B', soft: '#9CCDB4', ink: '#F1FFF8', card: '#0A2A1B', cardInk: '#F1FFF8', finish: 'gold'},
  slate: {bg: '#14171C', accent: '#FFD28A', soft: '#AAB2BF', ink: '#FFFFFF', card: '#20252D', cardInk: '#FFFFFF', finish: 'silver'},
};

export const getLook = (name: string, tint?: string, accent?: string, invert?: boolean): Look => {
  let l: Look = {...(LOOKS[name] ?? LOOKS.clean)};
  if (tint && TINTS[tint]) l = {...l, dark: true, glow: true, ...TINTS[tint]};
  if (accent) l.accent = accent;
  if (invert) {
    l = l.dark
      ? {...l, dark: false, glow: false, bg: '#F6F5F3', ink: '#17171A', soft: '#707076', card: '#FFFFFF', cardInk: '#17171A', accent2: '#17171A'}
      : {...l, dark: true, bg: l.accent, ink: '#FFFFFF', soft: 'rgba(255,255,255,.75)', accent: '#FFFFFF', accent2: '#FFFFFF', card: '#FFFFFF', cardInk: '#17171A', backdrop: 'burst'};
  }
  return l;
};

export const out5 = Easing.bezier(0.16, 1, 0.3, 1);
export const in4 = Easing.bezier(0.7, 0, 0.84, 0);
export const io = Easing.bezier(0.65, 0, 0.35, 1);
/** eased 0..1 over [from, from+dur] frames */
export const p = (f: number, from: number, dur: number, easing: any = out5) =>
  interpolate(f, [from, from + Math.max(dur, 0.001)], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing});
export const mix = (t: number, a: number, b: number) => a + (b - a) * t;
export const pop = (f: number, fps: number, delay = 0) =>
  f < delay ? 0 : spring({frame: f - delay, fps, config: {damping: 13, stiffness: 170, mass: 0.7}});
export const alpha = (c: string, a: number) => `color-mix(in srgb, ${c} ${a * 100}%, transparent)`;
export const face = (x: Face) => ({...x});
