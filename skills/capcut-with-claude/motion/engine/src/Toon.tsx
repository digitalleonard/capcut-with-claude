import {AbsoluteFill, useVideoConfig} from 'remotion';
import {Actor, INK} from './Actor';
import {PROPS, SETS} from './Props';
import {io, mix, p, pop} from './theme';
import type {P} from './Text';

const NIGHT: Record<string, [string, number]> = {day: ['#fff', 0], dusk: ['#a8506a', 0.34], night: ['#131c4a', 0.66], dim: ['#2a2540', 0.44]};
const size = (y: number) => mix(Math.min(1, Math.max(0, (y - 730) / 330)), 0.8, 1.16); // further forward is bigger

const Room = ({r}: {r: any}) => {
  const side = r.side ?? `color-mix(in srgb, ${r.wall} 86%, #1a1030)`, ceil = r.ceil ?? `color-mix(in srgb, ${r.wall} 62%, #fff)`; const s = {stroke: INK, strokeWidth: 5}; const ln = `color-mix(in srgb, ${r.floor} 80%, #1a1030)`;
  return <g><path d="M-200 -200H2120L1620 110H300z" fill={ceil} {...s} /><path d="M-200 -200L300 110V730L-200 1160z" fill={side} {...s} /><path d="M2120 -200L1620 110V730L2120 1160z" fill={`color-mix(in srgb, ${r.wall} 78%, #1a1030)`} {...s} /><path d="M300 110H1620V730H300z" fill={r.wall} {...s} />
    {r.wallTiles && <g stroke={`color-mix(in srgb, ${r.wall} 82%, #1a1030)`} strokeWidth={3}>{Array.from({length: 7}, (_, i) => <path key={i} d={`M300 ${420 + i * 52}H1620`} />)}{Array.from({length: 24}, (_, i) => <path key={'v' + i} d={`M${350 + i * 54} 420V730`} />)}</g>}
    {r.panel && <g><path d="M300 540H1620V730H300z" fill="#1a1030" opacity={0.22} /><path d="M300 540H1620" {...s} /></g>}
    <path d="M300 730H1620L2120 1160H-200z" fill={r.floor} {...s} /><clipPath id="fl"><path d="M300 730H1620L2120 1160H-200z" /></clipPath>
    <g clipPath="url(#fl)" stroke={ln} strokeWidth={4}>{(r.tiles || r.wood) && Array.from({length: 21}, (_, i) => <path key={i} d={`M${960 + (i - 10) * 150} 730L${960 + (i - 10) * 340} 1160`} />)}{(r.tiles ? [775, 838, 920, 1025] : []).map((y) => <path key={y} d={`M-300 ${y}H2300`} />)}</g>
    {!r.wallTiles && <path d="M300 712H1620V730H300z" fill="#fff" opacity={0.35} />}</g>;
};
const Out = ({k, time}: {k: string; time: string}) => {
  const sky = {day: ['#8fd0ee', '#dff2f7'], dusk: ['#e98a6a', '#ffd9a0'], night: ['#1a2350', '#3b4a86'], dim: ['#8593a6', '#c3ccd6']}[time] ?? ['#8fd0ee', '#dff2f7']; const s = {stroke: INK, strokeWidth: 5};
  if (k === 'plain') return <><defs><radialGradient id="pl"><stop offset="0" stopColor="#f7f3ea" /><stop offset="1" stopColor="#d9d2c4" /></radialGradient></defs><rect x={-400} y={-300} width={2720} height={1700} fill="url(#pl)" /></>;
  if (k === 'table') return <><rect x={-400} y={-300} width={2720} height={1000} fill="#6f6257" /><path d="M-400 560H2320V1400H-400z" fill="#a5693f" {...s} />{[680, 830, 1010].map((y) => <path key={y} d={`M-400 ${y}q700 -24 1300 4t1500 -8`} fill="none" stroke="#8a5432" strokeWidth={6} />)}</>;
  return <><defs><linearGradient id="sk" x2="0" y2="1"><stop offset="0" stopColor={sky[0]} /><stop offset="1" stopColor={sky[1]} /></linearGradient></defs><rect x={-400} y={-300} width={2720} height={1100} fill="url(#sk)" />
    {time === 'night' ? <>{Array.from({length: 40}, (_, i) => <circle key={i} cx={(i * 347) % 1920} cy={(i * 131) % 420} r={1.6 + (i % 3)} fill="#fff" opacity={0.8} />)}<circle cx={1480} cy={170} r={58} fill="#fff6d6" /></> : <g fill="#fff" opacity={0.85}>{[[330, 190], [980, 130], [1540, 230]].map(([x, y]) => <path key={x} d={`M${x} ${y}q10 -44 56 -34q30 -46 80 -12q56 -6 52 46z`} />)}</g>}
    {k === 'city' && Array.from({length: 13}, (_, i) => {const h = 230 + (i * 97) % 260, x = -40 + i * 160; const c = time === 'night' ? '#26305f' : ['#b98d74', '#8fa3ad', '#c9a883', '#9a8fa8'][i % 4]; return <g key={i}><rect x={x} y={760 - h} width={154} height={h + 20} fill={c} {...s} />{Array.from({length: Math.floor(h / 62)}, (_, r) => [0, 1, 2].map((q) => <rect key={r + '-' + q} x={x + 20 + q * 42} y={784 - h + r * 58} width={26} height={34} fill={(i * 5 + r * 3 + q) % 4 ? (time === 'night' ? '#1a2350' : '#d8e8ee') : '#ffd873'} stroke={INK} strokeWidth={3} />))}</g>;})}
    {k === 'grass' && <path d="M-200 720q400 -110 860 -30t1300 -20v200H-200z" fill={time === 'night' ? '#2f5a4d' : '#8cc07a'} {...s} />}
    <path d="M-400 760H2320V1400H-400z" fill={k === 'city' ? '#8a8f99' : '#74b066'} {...s} />{k === 'city' && <><path d="M-400 900H2320V1400H-400z" fill="#4e535e" {...s} />{Array.from({length: 10}, (_, i) => <path key={i} d={`M${-60 + i * 230} 1010h120`} stroke="#e9d27a" strokeWidth={14} />)}</>}</>;
};

/** A drawn cartoon scene: a place, props and characters, seen through a camera.
    set, time, cast [{who, x, y, pose, mood, ...}], props [{name, x, y, ...}], without [prop names], shot (wide, medium, close), on, cam (push, pull, left, right, still) */
export const Toon = ({e, f}: P) => {
  const {fps, width: W, height: H} = useVideoConfig(); const set = SETS[e.set] ?? SETS.plain; const time = e.time ?? 'day'; const T = p(f, 0, (e.len ?? 5) * fps, (x: number) => x); const lit = time === 'night' || time === 'dim' ? 'night' : time;
  const cast = (e.cast ?? []).map((c: any, i: number) => {const y = c.y ?? 960, s = (c.s ?? 1) * size(y); let x = (c.x ?? 50) * 19.2; const wk = c.walk ? p(f, 0, (c.walkDur ?? 2.2) * fps, (q: number) => q) : 1; if (c.walk) x = mix(wk, c.walk * 19.2, x); return {c, x, y, s, i};});
  const items = [...set.items.filter((q) => !(e.without ?? []).includes(q[0])).map(([name, x, y, o]) => ({name, x, y, o: {sky: time === 'day' ? undefined : lit, ...(o ?? {})}})), ...(e.props ?? []).map((q: any) => ({name: q.name, x: (q.x ?? 50) * 19.2, y: q.y ?? 900, o: q}))];
  const all = [...items.map((q, i) => ({y: q.o.front ? 9999 : q.y, k: 'p' + i, el: () => {const D = PROPS[q.name]; if (!D) return null; const at = (q.o.at ?? 0) * fps; if (f < at) return null; const sc = (q.o.s ?? 1) * (at ? pop(f - at, fps) : 1) * (q.o.flip ? -1 : 1); return <g transform={`translate(${q.x} ${q.y}) rotate(${q.o.r ?? 0}) scale(${sc} ${Math.abs(sc)})`}>{D({o: q.o, f: f - at, fps})}</g>;}})),
    ...cast.map((q: any) => ({y: q.c.front ? 10000 + q.y : q.y + 1, k: 'c' + q.i, el: () => <g transform={`translate(${q.x} ${q.y}) scale(${q.s})`}><Actor c={q.c} f={f} fps={fps} seed={q.i * 1.3 + 0.4} /></g>}))].sort((a, b) => a.y - b.y);
  // camera
  const ar = W / H, base = ar >= 16 / 9 ? 1 : 1; const on = cast.find((q: any) => q.c.who === e.on) ?? cast[0]; const shot = typeof e.shot === 'object' ? e.shot : null; const z0 = shot?.z ?? {wide: 1, medium: 1.62, close: 2.75}[e.shot as string] ?? 1;
  const fx = shot ? shot.x * 19.2 : e.shot && e.shot !== 'wide' && on ? on.x : ar < 1.5 && on ? on.x : 960, fy = shot ? shot.y * 10.8 : on && e.shot === 'close' ? on.y - 405 * on.s : on && e.shot === 'medium' ? on.y - 330 * on.s : 540;
  const cam = e.cam ?? 'push', E = p(f, 0, (e.len ?? 5) * fps, io); const z = z0 * base * (cam === 'pull' ? mix(E, 1.12, 1.01) : cam === 'still' ? 1.01 : cam === 'push' ? mix(E, 1.01, 1.12) : 1.09); const vh = 1080 / z, vw = Math.min(1080 * ar, 1920) / z; const pan = cam === 'left' ? mix(T, 0.045, -0.045) * vw : cam === 'right' ? mix(T, -0.045, 0.045) * vw : 0;
  const lift = e.captions === false ? 0 : 0.03 * vh; const cx = Math.min(1920 - vw / 2, Math.max(vw / 2, fx + pan)), cy = Math.min(1080 - vh / 2, Math.max(vh / 2 - (z > 1.4 ? 60 : 0), fy + lift));
  const [nc, no] = NIGHT[time] ?? NIGHT.day; const glow = [...(set.glow ?? []), ...(e.glow ?? [])] as number[][]; const flick = 1 + Math.sin(f / 9) * 0.012 + Math.sin(f / 23) * 0.012;
  return <AbsoluteFill style={{background: '#17131f'}}><svg width={W} height={H} viewBox={`${cx - vw / 2} ${cy - vh / 2} ${vw} ${vh}`} preserveAspectRatio="xMidYMid slice" style={{isolation: 'isolate'}}>
    <defs><radialGradient id="gl"><stop offset="0" stopColor="#000" /><stop offset="0.45" stopColor="#000" stopOpacity={0.72} /><stop offset="1" stopColor="#000" stopOpacity={0} /></radialGradient><radialGradient id="wm"><stop offset="0" stopColor="#ffdc93" stopOpacity={0.55} /><stop offset="1" stopColor="#ffb45e" stopOpacity={0} /></radialGradient><radialGradient id="vg" r="0.75"><stop offset="0.55" stopColor="#120c1c" stopOpacity={0} /><stop offset="1" stopColor="#120c1c" stopOpacity={0.42} /></radialGradient>
      <mask id="nm"><rect x={-400} y={-300} width={2720} height={1700} fill="#fff" />{glow.map(([x, y, r], i) => <circle key={i} cx={x} cy={y} r={r * flick} fill="url(#gl)" />)}</mask></defs>
    {set.room ? <Room r={{...set.room, ...(e.room ?? {})}} /> : <Out k={set.out ?? 'plain'} time={time} />}
    {all.map((q) => <g key={q.k}>{q.el()}</g>)}
    {no > 0 && <><rect x={-400} y={-300} width={2720} height={1700} fill={nc} opacity={no} mask="url(#nm)" style={{mixBlendMode: 'multiply'}} />{time !== 'dusk' && glow.map(([x, y, r], i) => <circle key={i} cx={x} cy={y} r={r * 0.9 * flick} fill="url(#wm)" style={{mixBlendMode: 'soft-light'}} />)}</>}
    <rect x={cx - vw / 2} y={cy - vh / 2} width={vw} height={vh} fill="url(#vg)" /></svg></AbsoluteFill>;
};

/** Level card: "Level 1 / The Dishwasher" with a ladder that fills up as the video goes on */
export const Level = ({e, f}: P) => {
  const {fps, width: W, height: H} = useVideoConfig(); const u = Math.min(W, H) / 1080; const n = e.n ?? 1, of = e.of ?? 10; const wob = (i: number) => ((i * 37) % 7 - 3) * 0.9 + Math.sin(f / 7 + i * 1.9) * 0.7; const words = String(e.title ?? '').split(' '); let k = 0; const per = W > H ? 150 : 118;
  return <AbsoluteFill style={{background: '#0d0b12', alignItems: 'center', justifyContent: 'center', fontFamily: 'Inter', color: '#fff'}}>
    <div style={{fontWeight: 800, fontSize: 58 * u, color: e.color ?? '#ff9a55', letterSpacing: '0.02em', transform: `scale(${pop(f, fps)})`}}>{e.label ?? `Level ${n}`}</div>
    <div style={{display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: `0 ${44 * u}px`, padding: `0 ${60 * u}px`, marginTop: 10 * u}}>{words.map((w, i) => <span key={i} style={{display: 'inline-flex'}}>{[...w].map((c) => {const q = k++; const s = pop(f, fps, 4 + q * 1.2); return <span key={q} style={{display: 'inline-block', fontWeight: 800, fontSize: per * u, letterSpacing: '-0.02em', lineHeight: 1.15, transform: `translateY(${(1 - s) * 40 * u}px) rotate(${wob(q)}deg) scale(${s})`}}>{c}</span>;})}</span>)}</div>
    {of > 1 && <div style={{display: 'flex', gap: 14 * u, marginTop: 46 * u}}>{Array.from({length: of}, (_, i) => <div key={i} style={{width: 46 * u, height: 12 * u, borderRadius: 9, background: i < n ? e.color ?? '#ff9a55' : '#35313f', transform: `scaleY(${i === n - 1 ? 1 + 1.2 * pop(f, fps, 14) : 1})`}} />)}</div>}</AbsoluteFill>;
};
