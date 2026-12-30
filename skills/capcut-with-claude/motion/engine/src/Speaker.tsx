import {AbsoluteFill, OffthreadVideo, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {alpha, io, Look, mix, p, pop} from './theme';
import type {SceneT} from './types';

/** One place the speaker can be. Pixels on the real frame; editor.py works these out from words such as "left circle". */
export type Spot = {x: number; y: number; w: number; h: number; shape: string; r: number; tilt?: number; full?: boolean; off?: boolean; frame?: string; zoom?: number};
type Pt = [number, number];
const N = 24; // points per quarter. Every shape has 4 * N points in the same order, so any shape can turn into any other

const corners = (w: number, h: number, rs: number[]): Pt[] => {
  const c: [number, number, number][] = [[rs[0], rs[0], 180], [w - rs[1], rs[1], 270], [w - rs[2], h - rs[2], 0], [rs[3], h - rs[3], 90]];
  return c.flatMap(([cx, cy, a], i) => Array.from({length: N}, (_, k): Pt => {const t = (a + (90 * k) / (N - 1)) * Math.PI / 180; return [cx + rs[i] * Math.cos(t), cy + rs[i] * Math.sin(t)];}));
};
const along = (v: Pt[]): Pt[] => { // evenly spaced points around a polygon
  const L = v.map((a, i) => Math.hypot(v[(i + 1) % v.length][0] - a[0], v[(i + 1) % v.length][1] - a[1])); const T = L.reduce((a, b) => a + b, 0);
  return Array.from({length: 4 * N}, (_, k): Pt => {let d = (T * k) / (4 * N), i = 0; while (d > L[i]) {d -= L[i]; i++;} const a = v[i], b = v[(i + 1) % v.length], t = d / L[i]; return [mix(t, a[0], b[0]), mix(t, a[1], b[1])];});
};
const turn = (a: Pt[], w: number, h: number): Pt[] => { // line the points up with the rectangle's corners, so a morph never twists
  let n = 0, d = 1e9; a.forEach(([x, y], i) => {const q = Math.abs(Math.atan2((y - h / 2) / h, (x - w / 2) / w) + Math.PI * 0.75); if (q < d) {d = q; n = i;}});
  return a.map((_, i) => a[(i + n - N / 2 + a.length) % a.length]);
};
export const outline = (s: string, w: number, h: number, r: number, f = 0): Pt[] => {
  const m = Math.min(w, h) / 2;
  if (s === 'circle') return corners(w, h, [m, m, m, m]);
  if (s === 'arch') return corners(w, h, [w / 2, w / 2, r, r].map((q) => Math.min(q, m)));
  if (s === 'hexagon') return turn(along([[w * 0.25, 0], [w * 0.75, 0], [w, h / 2], [w * 0.75, h], [w * 0.25, h], [0, h / 2]]), w, h);
  if (s === 'diamond') return turn(along([[w * 0.42, h * 0.08], [w * 0.5, 0], [w * 0.58, h * 0.08], [w * 0.92, h * 0.42], [w, h * 0.5], [w * 0.92, h * 0.58], [w * 0.58, h * 0.92], [w * 0.5, h], [w * 0.42, h * 0.92], [w * 0.08, h * 0.58], [0, h * 0.5], [w * 0.08, h * 0.42]]), w, h);
  if (s === 'blob') return Array.from({length: 4 * N}, (_, k): Pt => {const a = Math.PI * (1 + (2 * k) / (4 * N)); const q = 0.9 + 0.055 * Math.sin(3 * a + f / 26) + 0.045 * Math.sin(2 * a - f / 34); return [w / 2 + (w / 2) * q * Math.cos(a), h / 2 + (h / 2) * q * Math.sin(a)];});
  const k = Math.min(s === 'square' ? r * 0.35 : r, m); return corners(w, h, [k, k, k, k]);
};
const poly = (a: Pt[]) => `polygon(${a.map(([x, y]) => `${x.toFixed(1)}px ${y.toFixed(1)}px`).join(',')})`;
const between = (a: Pt[], b: Pt[], t: number): Pt[] => a.map(([x, y], i) => [mix(t, x, b[i][0]), mix(t, y, b[i][1])]);

/** The recording, cropped so the face stays in the middle of whatever shape it is in */
const Video = ({v, w, h, q, z, at, start, src, matte}: any) => {
  const T: number[][] = v.track?.length ? v.track : [[0, v.faceX ?? 0.5, v.faceY ?? 0.38, v.faceH ?? 0.3]];
  let i = T.findIndex((k) => k[0] > at); if (i < 0) i = T.length; const a = T[Math.max(0, i - 1)], b = T[Math.min(T.length - 1, i)]; const t = b[0] > a[0] ? (at - a[0]) / (b[0] - a[0]) : 0;
  const [fx, fy, fh] = [1, 2, 3].map((n) => mix(t, a[n], b[n])); const vw = v.w ?? 1920, vh = v.h ?? 1080; const cover = Math.max(w / vw, h / vh);
  const close = Math.min(2.1, Math.max(1, (0.4 * h) / Math.max(1, fh * vh * cover))); const s = cover * mix(q, close, 1) * z; const dw = vw * s, dh = vh * s;
  const left = Math.min(0, Math.max(w - dw, mix(q, 0.5, vw * cover > w * 1.15 ? 0.5 : fx) * w - fx * dw)), top = Math.min(0, Math.max(h - dh, mix(q, 0.46, fy) * h - fy * dh));
  return <OffthreadVideo muted transparent={matte} src={staticFile(src)} trimBefore={matte ? 0 : Math.round(start * 30)} style={{position: 'absolute', left, top, width: dw, height: dh, maxWidth: 'none', objectFit: 'fill'}} />;
};

export const Speaker = ({v, sc, L, u, matte}: {v: any; sc: SceneT; L: Look; u: number; matte?: boolean}) => {
  const f = useCurrentFrame(); const {fps, width: W, height: H} = useVideoConfig(); const len = (sc.end - sc.start) * fps;
  const K: (Spot & {at: number})[] = sc.spots ?? []; if (!K.length) return null;
  let i = 0; while (i + 1 < K.length && f >= K[i + 1].at * fps) i++;
  const b = K[i], a = i ? K[i - 1] : sc.spotFrom ?? null; const t = a ? p(f, b.at * fps, 21, io) : 1; const A = a ?? b;
  const g = (k: 'x' | 'y' | 'w' | 'h' | 'r') => mix(t, A[k], b[k]); const q = mix(t, A.full ? 1 : 0, b.full ? 1 : 0); const w = g('w'), h = g('h');
  const slow = mix(p(f, 0, len, io), ...((sc.zoom ?? [1, 1.06]) as [number, number])); let punch = 1;
  for (const k of sc.punch ?? []) if (f >= k.at * fps) punch = mix(p(f, k.at * fps, 7), punch, k.z);
  const z = mix(q, 1, mix(a ? t : 1, sc.zoomFrom ?? slow, slow) * punch); const at = sc.start + f / fps;
  if (q === 1) return <AbsoluteFill style={{overflow: 'hidden'}}><Video v={v} w={W} h={H} q={1} z={z} at={at} start={sc.start} src={matte ? sc.matteSrc : v.src} matte={matte} /></AbsoluteFill>;
  const born = a ? 1 : pop(f - b.at * fps, fps), sway = (1 - q) * u; const cut = b.shape === 'cutout';
  const box: any = {position: 'absolute', left: g('x') - w / 2, top: g('y') - h / 2 + (cut ? 0 : Math.sin(at * 1.3) * 5 * sway), width: w, height: h, transform: `rotate(${mix(t, A.tilt ?? 0, b.tilt ?? 0) + (cut ? 0 : Math.sin(at * 0.9) * 0.5 * (1 - q))}deg) scale(${born})`};
  if (cut) return <div style={{...box, transformOrigin: '50% 100%', filter: `drop-shadow(0 ${10 * u}px ${30 * u}px rgba(0,0,0,.35))`}}><div style={{position: 'absolute', inset: 0, overflow: 'hidden'}}><Video v={v} w={w} h={h} q={0} z={z} at={at} start={sc.start} src={sc.matteSrc} matte /></div></div>;
  const e = (b.frame === 'none' ? 0 : 7) * u * (1 - q); const cr = g('r');
  const line = (ww: number, hh: number) => between(outline(A.shape, ww, hh, cr, at * 30), outline(b.shape, ww, hh, cr, at * 30), t);
  const o = 26 * u, ring = line(w + 2 * o, h + 2 * o); const rk = (1 - q) * p(f, b.at * fps + 8, 22);
  return <div style={box}>
    {b.frame !== 'none' && b.frame !== 'plain' && w > 240 * u && <svg width={w + 2 * o} height={h + 2 * o} style={{position: 'absolute', left: -o, top: -o, overflow: 'visible', opacity: rk}}>
      <polygon points={ring.map((k) => k.join(',')).join(' ')} fill="none" stroke={alpha(L.ink, 0.5)} strokeWidth={3 * u} strokeDasharray={`${2 * u} ${15 * u}`} strokeLinecap="round" strokeDashoffset={-at * 34 * u} /></svg>}
    <div style={{position: 'absolute', inset: 0, filter: `drop-shadow(0 ${22 * u}px ${38 * u}px rgba(0,0,0,${0.34 * (1 - q)}))`}}>
      <div style={{position: 'absolute', inset: 0, background: L.accent, clipPath: poly(line(w, h))}}>
        <div style={{position: 'absolute', inset: e, clipPath: poly(line(w - 2 * e, h - 2 * e)), overflow: 'hidden', background: '#111'}}><Video v={v} w={w - 2 * e} h={h - 2 * e} q={q} z={z} at={at} start={sc.start} src={v.src} /></div></div></div></div>;
};
