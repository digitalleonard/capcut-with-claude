import {AbsoluteFill, random, useCurrentFrame, useVideoConfig} from 'remotion';
import {alpha, Look, p} from './theme';

const Grid = ({L, s, strong}: {L: Look; s: number; strong?: boolean}) => {
  const c = alpha(L.ink, L.dark ? 0.1 : strong ? 0.13 : 0.085);
  const d = alpha(L.ink, L.dark ? 0.22 : 0.24);
  return <AbsoluteFill style={{left: 0, top: 0,
    backgroundImage: `radial-gradient(${d} ${s / 34}px, transparent ${s / 34 + 0.6}px), linear-gradient(${c} 1.5px, transparent 1.5px), linear-gradient(90deg, ${c} 1.5px, transparent 1.5px)`,
    backgroundSize: `${s}px ${s}px`, backgroundPosition: `${-s / 2}px ${-s / 2}px, 0 0, 0 0`,
    maskImage: 'radial-gradient(ellipse 62% 62% at 50% 50%, #000 35%, transparent 100%)'}} />;
};
const Noise = ({o, f, freq = 0.9, id}: {o: number; f: number; freq?: number; id: string}) => (
  <AbsoluteFill style={{opacity: o, mixBlendMode: 'overlay'}}>
    <svg width="100%" height="100%"><filter id={id}><feTurbulence type="fractalNoise" baseFrequency={freq} numOctaves={freq < 0.1 ? 5 : 2} seed={f} stitchTiles="stitch" />
      <feColorMatrix type="saturate" values="0" /></filter><rect width="100%" height="100%" filter={`url(#${id})`} /></svg>
  </AbsoluteFill>
);

export const Backdrop = ({L, kind, seed}: {L: Look; kind?: string; seed: string}) => {
  const f = useCurrentFrame();
  const {width: W, height: H} = useVideoConfig();
  const u = Math.min(W, H) / 1080;
  const k = kind ?? L.backdrop;
  const draw = p(f, 0, 34);
  const R = Math.max(W, H);
  return (
    <AbsoluteFill style={{background: L.bg, overflow: 'hidden'}}>
      {k === 'grid' && <><AbsoluteFill style={{background: `radial-gradient(circle at 50% 42%, ${L.dark ? alpha(L.accent, 0.16) : '#fff'}, transparent 70%)`}} /><Grid L={L} s={108 * u} /></>}
      {k === 'softgrid' && (() => {const s = 96 * u, c = alpha(L.ink, 0.12), dx = (f * 0.22 * u) % s; const cols = Math.ceil(W / s), rows = Math.ceil(H / s); return <>
        <AbsoluteFill style={{background: `radial-gradient(circle at ${22 + random(seed + 'gx') * 56}% 40%, ${alpha('#fff', 0.75)}, transparent 60%), radial-gradient(circle at ${random(seed + 'ax') > 0.5 ? 104 : -4}% ${20 + random(seed + 'ay') * 70}%, ${alpha(L.accent, 0.2)}, transparent 42%)`}} />
        <div style={{position: 'absolute', left: -s, top: -s, width: W + 2 * s, height: H + 2 * s, transform: `translate(${dx}px, ${dx * 0.5}px)`, backgroundImage: `linear-gradient(${c} ${2 * u}px, transparent ${2 * u}px), linear-gradient(90deg, ${c} ${2 * u}px, transparent ${2 * u}px)`, backgroundSize: `${s}px ${s}px`}}>
          {Array.from({length: 7}).map((_, i) => {const r = (n: string) => random(seed + n + i); return <div key={i} style={{position: 'absolute', left: (Math.floor(r('cx') * cols) + 1) * s + 2 * u, top: (Math.floor(r('cy') * rows) + 1) * s + 2 * u, width: s - 2 * u, height: s - 2 * u, background: i % 3 === 2 ? alpha(L.ink, 0.5) : L.accent, opacity: 0.13 * Math.max(0, Math.sin(f / 26 + r('p') * 6.28))}} />;})}</div></>;})()}
      {k === 'glow' && <AbsoluteFill style={{background: `radial-gradient(ellipse 70% 42% at ${50 + Math.sin(f / 70) * 8}% 104%, ${alpha(L.accent, 0.34)}, transparent 70%), radial-gradient(circle at 50% 30%, ${alpha(L.ink, 0.05)}, transparent 60%)`}} />}
      {k === 'dots' && <AbsoluteFill style={{backgroundImage: `radial-gradient(${alpha(L.ink, 0.17)} ${2.6 * u}px, transparent ${3.2 * u}px)`, backgroundSize: `${46 * u}px ${46 * u}px`, backgroundPosition: `${f * 0.12 * u}px ${f * 0.07 * u}px`}} />}
      {k === 'gridlit' && <><AbsoluteFill style={{background: `radial-gradient(circle at 50% 42%, ${alpha('#fff', 0.55)}, transparent 55%), radial-gradient(circle at 50% 45%, transparent 45%, ${alpha('#08262b', 0.6)} 110%)`}} /><Grid L={L} s={120 * u} strong /><Noise id={'n' + seed} o={0.3} f={2} freq={0.02} /></>}
      {k === 'paper' && <><Noise id={'n' + seed} o={0.55} f={4} freq={0.006} /><Noise id={'m' + seed} o={0.25} f={3} freq={0.6} /></>}
      {k === 'arcs' && <>
        <AbsoluteFill style={{background: `radial-gradient(circle at 50% 45%, ${alpha(L.accent, L.dark ? 0.16 : 0.05)}, transparent 60%)`}} />
        <svg width={W} height={H} style={{position: 'absolute'}}>
          {[0, 1, 2].map((i) => <path key={i} pathLength={1} strokeDasharray="1" strokeDashoffset={1 - p(f, i * 5, 44)} fill="none" stroke={alpha(L.ink, 0.34 - i * 0.09)} strokeWidth={2.2 * u}
            d={i === 0 ? `M ${W * 1.02} ${H * -0.02} C ${W * 0.98} ${H * 0.5}, ${W * 0.2} ${H * 0.2}, ${W * -0.02} ${H * 1.02}`
              : `M ${W * -0.05} ${H * (0.62 + i * 0.12)} C ${W * 0.3} ${H * (1.0 + i * 0.05)}, ${W * 0.8} ${H * 0.9}, ${W * 1.05} ${H * (0.3 + i * 0.1)}`} />)}
        </svg><Grid L={L} s={150 * u} /></>}
      {k === 'bokeh' && <>
        <AbsoluteFill style={{background: `radial-gradient(circle at 50% 48%, ${alpha(L.accent, 0.38)}, transparent 58%)`}} />
        {Array.from({length: 46}).map((_, i) => {
          const r = (n: string) => random(seed + n + i);
          const big = r('b') > 0.86; const s = (big ? 34 + r('s') * 60 : 3 + r('s') * 7) * u;
          return <div key={i} style={{position: 'absolute', width: s, height: s, borderRadius: '50%', background: L.accent,
            left: `${((r('x') * 110 + f * (0.02 + r('v') * 0.05)) % 110) - 5}%`, top: `${((r('y') * 110 - f * (0.02 + r('q') * 0.06) + 1100) % 110) - 5}%`,
            opacity: (big ? 0.1 : 0.55) * (0.6 + 0.4 * Math.sin(f / 14 + i)), filter: `blur(${big ? 5 * u : 0.7 * u}px)`}} />;
        })}</>}
      {k === 'burst' && <><Grid L={L} s={120 * u} />
        {[[1, 0, 0], [0, 1, 180]].map(([x, y, rot], j) => <svg key={j} viewBox="-100 0 100 100" style={{position: 'absolute', width: R * 0.24, height: R * 0.24, [x ? 'right' : 'left']: 0, [y ? 'bottom' : 'top']: 0, transform: `rotate(${rot}deg)`, overflow: 'visible'} as any}>
          {[14, 42, 70].map((a, i) => <polygon key={i} points="0,-7 0,7 -88,0" fill={L.ink} transform={`rotate(${-a}) scale(${p(f, 3 + i * 3, 16)}) `} />)}</svg>)}</>}
      {k === 'rays' && <AbsoluteFill style={{left: '-50%', top: '-50%', width: '200%', height: '200%', background: `repeating-conic-gradient(from ${f * 0.25}deg, ${alpha(L.accent, 0.42)} 0 6deg, transparent 6deg 15deg)`,
        maskImage: 'radial-gradient(circle, transparent 8%, #000 30%, transparent 68%)', opacity: draw}} />}
      {k === 'rain' && <><AbsoluteFill style={{background: `radial-gradient(circle at 50% 45%, ${alpha(L.accent, 0.5)}, transparent 62%)`}} />
        {Array.from({length: 60}).map((_, i) => <div key={i} style={{position: 'absolute', width: 2 * u, height: (20 + random('h' + i) * 50) * u, background: alpha(L.ink, 0.35), left: `${random('x' + i) * 100}%`,
          top: `${((random('y' + i) * 120 + f * (1.2 + random('v' + i) * 1.4)) % 120) - 10}%`}} />)}</>}
    </AbsoluteFill>
  );
};

/** grade + vignette + grain, always on top of a scene */
export const Finish = ({L}: {L: Look}) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{pointerEvents: 'none'}}>
    <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 50%, transparent 58%, ${L.dark ? 'rgba(0,0,0,.5)' : 'rgba(30,25,20,.09)'} 115%)`}} />
    <Noise id="grain" o={L.dark ? 0.16 : 0.1} f={f % 6} />
  </AbsoluteFill>;
};
