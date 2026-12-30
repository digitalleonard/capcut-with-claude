import {useVideoConfig} from 'remotion';
import {Glyph} from './Icon';
import {io, mix, p, pop} from './theme';
import type {P} from './Text';

/** Stick figure. Angles in degrees, 0 = straight down, positive = toward the side it faces.
    [lean, near upper arm, near forearm, far upper arm, far forearm, near thigh, near shin, far thigh, far shin, drop] */
const POSE: Record<string, number[]> = {
  stand: [0, 16, 8, -16, -8, 8, 2, -8, -2, 0], point: [3, 88, 92, -20, -10, 10, 2, -10, -2, 0], up: [0, 142, 158, -20, -8, 8, 2, -8, -2, 0],
  think: [4, 40, 158, -14, 30, 8, 2, -8, -2, 0], cheer: [0, 134, 158, -134, -158, 16, 4, -16, -4, -12], shrug: [0, 48, 118, -48, -118, 9, 2, -9, -2, 0],
  sad: [14, 10, 4, 2, 4, 5, 0, -5, 0, 4], sit: [2, 52, 78, 40, 70, 84, 4, 78, -2, 46], hold: [2, 62, 96, 50, 96, 8, 2, -8, -2, 0], push: [20, 78, 88, 70, 84, 30, 6, -30, -44, 6],
};
export const POSES = Object.keys(POSE);
const lerp = (a: number[], b: number[], t: number) => a.map((x, i) => mix(t, x, b[i]));
const at = (o: number[], deg: number, l: number) => {const r = deg * Math.PI / 180; return [o[0] + Math.sin(r) * l, o[1] + Math.cos(r) * l];};

export const Stick = ({e, L, u, f}: P) => {
  const {fps, width: W} = useVideoConfig(); const t = f / fps; const H = (e.h ?? 620) * u; const s = H / 400;
  const list: any[] = [{at: e.at, pose: e.pose ?? 'stand', mood: e.mood}, ...(e.poses ?? [])]; let i = 0; while (i + 1 < list.length && t + e.at >= list[i + 1].at) i++;
  const now = list[i], was = list[Math.max(0, i - 1)]; const k = i ? p(f, (now.at - e.at) * fps, 9, io) : 1; const mood = [...list.slice(0, i + 1)].reverse().find((q) => q.mood)?.mood ?? 'calm';
  const wd = (e.walkDur ?? 1.6) * fps; const walking = e.walkFrom != null && f < wd; const wx = e.walkFrom != null ? ((e.walkFrom - (e.x ?? 50)) / 100) * W * (1 - p(f, 0, wd, (x: number) => x)) : 0;
  let a = lerp(POSE[was.pose] ?? POSE.stand, POSE[now.pose] ?? POSE.stand, k); const c = Math.sin(t * 9);
  if (walking) a = [5, c * 32, c * 32 + 22, -c * 32, -c * 32 + 22, -c * 30, -c * 30 - Math.max(0, c) * 34, c * 30, c * 30 - Math.max(0, -c) * 34, -Math.abs(Math.cos(t * 9)) * 5];
  const br = Math.sin(t * 2.4), jump = now.pose === 'cheer' ? -Math.abs(Math.sin(t * 6)) * 14 : 0; const flip = e.face === 'left' ? -1 : 1;
  const hip = [0, 232 + a[9] + jump], neck = at(hip, 180 - a[0], 108 + br); const sh = at(hip, 180 - a[0], 98 + br); const head = at(neck, 180 - a[0] * 1.5, 40);
  const ink = e.color ?? L.ink; const limb = (o: number[], x: number, y: number, l1: number, l2: number) => {const m = at(o, x, l1), n = at(m, y, l2); return {d: `M${o} L${m} L${n}`, end: n};};
  const na = limb(sh, a[1] + br * 1.5, a[2] + br * 2.5, 52, 50), fa = limb(sh, a[3] - br * 1.5, a[4] - br * 2.5, 52, 50), nl = limb(hip, a[5], a[6], 76, 78), fl = limb(hip, a[7], a[8], 76, 78);
  const blink = t % 3.4 < 0.11 ? 0.1 : 1; const talk = e.talk ? Math.abs(Math.sin(t * 13)) * Math.abs(Math.sin(t * 3.1)) : 0; const [hx, hy] = head; const look = 7;
  const mouth = talk > 0.12 ? <ellipse cx={hx + look} cy={hy + 15} rx={7} ry={2 + talk * 8} fill={ink} /> : <path d={mood === 'happy' ? `M${hx + look - 11} ${hy + 11} q11 13 22 0` : mood === 'sad' ? `M${hx + look - 10} ${hy + 19} q10 -11 20 0` : mood === 'shock' ? `M${hx + look - 6} ${hy + 15} a6 8 0 1 0 12 0 a6 8 0 1 0 -12 0` : `M${hx + look - 9} ${hy + 14} h18`} fill={mood === 'shock' ? ink : 'none'} stroke={ink} strokeWidth={4} strokeLinecap="round" />;
  const st = {fill: 'none', stroke: ink, strokeWidth: 9, strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const}; const sp = pop(f, fps, 10);
  return <div style={{position: 'relative', width: 240 * s, height: 400 * s, transform: `translateX(${wx}px)`}}>
    <svg width={240 * s} height={400 * s} viewBox="-120 0 240 400" style={{overflow: 'visible', transform: `scale(${flip},1)`}}>
      <ellipse cx={0} cy={392} rx={62 + jump} ry={7} fill={ink} opacity={0.12} />
      <path d={fa.d} {...st} opacity={0.75} /><path d={fl.d} {...st} opacity={0.75} /><path d={`M${hip} L${neck}`} {...st} />
      {e.scarf !== false && <path d={`M${sh[0] - 13} ${sh[1] - 4} q13 12 26 0`} fill="none" stroke={L.accent} strokeWidth={13} strokeLinecap="round" />}
      <path d={nl.d} {...st} /><path d={na.d} {...st} />
      <circle cx={hx} cy={hy} r={38} fill={e.fill ?? (L.dark ? L.bg : '#fff')} stroke={ink} strokeWidth={8} />
      {[-7, 15].map((x) => <ellipse key={x} cx={hx + look + x - 4} cy={hy - 5} rx={mood === 'shock' ? 5.5 : 4} ry={(mood === 'shock' ? 7.5 : 6) * blink} fill={ink} />)}
      {mood === 'angry' && <path d={`M${hx - 13} ${hy - 20} l14 6 M${hx + 27} ${hy - 20} l-14 6`} stroke={ink} strokeWidth={5} strokeLinecap="round" />}{mouth}</svg>
    {e.prop && <div style={{position: 'absolute', left: (120 + flip * (na.end[0] + (now.pose === 'up' ? 46 : 0))) * s, top: na.end[1] * s, transform: `translate(-50%,${now.pose === 'up' ? -96 : -62}%) scale(${sp})`}}><Glyph name={e.prop} size={96 * s} color={L.accent} /></div>}
    {e.say && <div style={{position: 'absolute', left: (120 + flip * (hx + 56)) * s, top: (hy - 62) * s, transform: `translate(${flip < 0 ? '-100%' : '0'},-50%) scale(${sp})`, transformOrigin: flip < 0 ? 'right bottom' : 'left bottom', ...L.small, fontSize: 52 * u, lineHeight: 1.1, whiteSpace: 'nowrap', color: L.cardInk, background: L.card, border: `${5 * u}px solid ${ink}`, borderRadius: 30 * u, padding: `${14 * u}px ${28 * u}px`}}>{e.say}</div>}
  </div>;
};
