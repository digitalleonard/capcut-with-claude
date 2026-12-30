import {io, mix, p, pop} from './theme';

export const INK = '#211c26';
/** Angles in degrees: 0 hangs straight down, + goes to the right of the frame.
    [lean, right upper arm, right forearm, left upper arm, left forearm, right thigh, right shin, left thigh, left shin, drop] */
const POSE: Record<string, number[]> = {
  stand: [0, 14, 5, -14, -5, 5, 1, -5, -1, 0], point: [0, 84, 90, -14, -5, 5, 1, -5, -1, 0], think: [0, 32, 196, -22, 62, 5, 1, -5, -1, 0],
  cheer: [0, 138, 162, -138, -162, 9, 2, -9, -2, -8], shrug: [0, 34, 112, -34, -112, 5, 1, -5, -1, 0], sad: [0, 7, -5, -7, 5, 3, 0, -3, 0, 6],
  hold: [0, 28, -112, -28, 112, 5, 1, -5, -1, 0], work: [0, 32, -62, -32, 62, 5, 1, -5, -1, 0], phone: [0, 26, -128, -13, -4, 5, 1, -5, -1, 0], headhands: [0, 122, 197, -122, -197, 5, 1, -5, -1, 0],
  crossed: [0, 20, -98, -20, 98, 5, 1, -5, -1, 0], carry: [0, 60, 150, -14, -5, 5, 1, -5, -1, 0], give: [0, 62, 78, -14, -5, 5, 1, -5, -1, 0], sit: [0, 22, -58, -22, 58, 0, 0, 0, 0, 74], hips: [0, 48, -52, -48, 52, 7, 2, -7, -2, 0],
};
const OVER = new Set(['think', 'headhands', 'hold', 'phone', 'crossed', 'work', 'carry', 'sit']); // arms pass in front of the body
const lerp = (a: number[], b: number[], t: number) => a.map((x, i) => mix(t, x, b[i]));
const at = (o: number[], d: number, l: number) => {const r = d * Math.PI / 180; return [o[0] + Math.sin(r) * l, o[1] + Math.cos(r) * l];};
const shade = (c: string, k = 18) => `color-mix(in srgb, ${c} ${100 - k}%, #1a1030)`;

/** Small things for the hand. Drawn around 0,0 */
export const Held = ({n}: {n: string}) => {
  const s = {stroke: INK, strokeWidth: 5, strokeLinejoin: 'round' as const, strokeLinecap: 'round' as const};
  switch (n) {
    case 'phone': return <g {...s}><rect x={-19} y={-34} width={38} height={66} rx={7} fill="#2b2f3a" /><rect x={-13} y={-26} width={26} height={48} rx={2} fill="#9fdcff" stroke="none" /></g>;
    case 'paper': return <g {...s}><path d="M-32 -42h64v80h-64z" fill="#fffdf4" /><path d="M-20 -24h40M-20 -8h40M-20 8h26" strokeWidth={4} stroke="#8d8896" /></g>;
    case 'cash': return <g {...s}><rect x={-44} y={-26} width={88} height={44} rx={4} fill="#7cc48a" transform="rotate(-8)" /><circle cx={0} cy={-4} r={11} fill="#d7f0d8" /></g>;
    case 'cup': return <g {...s}><path d="M-20 -30h40l-5 52h-30z" fill="#fff" /><path d="M-18 -10h36l-2 18h-32z" fill="#b9774a" stroke="none" /></g>;
    case 'plate': return <g {...s}><ellipse rx={62} ry={15} fill="#fff" /><path d="M-30 -6q30 -46 60 0z" fill="#e58a4e" /><path d="M-8 -30q8 -14 18 -6" fill="none" stroke="#4f9a53" strokeWidth={7} /></g>;
    case 'dish': return <g {...s}><circle r={46} fill="#fff" /><circle r={29} fill="none" stroke="#c9d3de" strokeWidth={4} /></g>;
    case 'mic': return <g {...s}><path d="M-6 0h12l-3 56h-6z" fill="#3b3f4a" /><circle cy={-12} r={18} fill="#9aa2b1" /></g>;
    case 'knife': return <g {...s}><path d="M-8 0h16v34h-16z" fill="#7a4a2c" /><path d="M-9 0h18v-62q-18 6 -18 34z" fill="#dfe6ee" /></g>;
    case 'pan': return <g {...s}><path d="M40 -6h64" strokeWidth={16} /><path d="M-52 -16h96l-12 32h-72z" fill="#4a4e59" /></g>;
    case 'book': return <g {...s}><path d="M-46 -26q23 -12 46 0q23 -12 46 0v52q-23 -12 -46 0q-23 -12 -46 0z" fill="#fffdf4" /><path d="M0 -26v52" /></g>;
    case 'trophy': return <g {...s}><path d="M-26 -52h52q0 46 -20 52v14h14v12h-40v-12h14v-14q-20 -6 -20 -52z" fill="#f5c542" /></g>;
    case 'case': return <g {...s}><path d="M-14 0v-12h28v12" fill="none" /><rect x={-50} y={0} width={100} height={64} rx={8} fill="#8a5a36" /><path d="M-50 26h100" /></g>;
    case 'bag': return <g {...s}><path d="M-14 0q14 -34 28 0" fill="none" /><path d="M-34 0h68l8 74h-84z" fill="#e8c27a" /></g>;
    case 'key': return <g {...s}><circle cy={-14} r={15} fill="#f5c542" /><circle cy={-14} r={5} fill="#fff" /><path d="M0 1v40M0 28h13M0 40h10" strokeWidth={8} stroke={INK} /></g>;
    case 'ticket': return <g {...s}><path d="M-46 -24h92v14a10 10 0 0 0 0 20v14h-92v-14a10 10 0 0 0 0 -20z" fill="#ffe28a" /><path d="M-24 -6h34M-24 8h48" strokeWidth={4} /></g>;
    default: return null;
  }
};
export const HELD = ['phone', 'paper', 'cash', 'cup', 'plate', 'dish', 'mic', 'knife', 'pan', 'book', 'trophy', 'case', 'bag', 'key', 'ticket'];

const Hair = ({k, c, back}: {k: string; c: string; back?: boolean}) => {
  const s = {fill: c, stroke: INK, strokeWidth: 6, strokeLinejoin: 'round' as const}; if (k === 'none') return null;
  if (back && k !== 'tuft') return <path d={k === 'long' ? 'M-104 6q-6 -112 104 -112t104 112v84q-104 34 -208 0z' : 'M-101 6q-4 -110 101 -110t101 110q-30 62 -101 62t-101 -62z'} {...s} />;
  switch (k) {
    case 'tuft': return <path d="M-52 -88q-14 -34 10 -46q-2 18 12 22q4 -34 36 -36q-12 14 -4 28q20 -18 44 -4q-20 4 -18 22q14 0 20 14q-50 -22 -100 0z" {...s} />;
    case 'short': return <path d="M-101 -12q-8 -96 101 -98t101 98q-14 -36 -34 -46q-34 16 -78 6q-26 -4 -48 -14q-30 14 -42 54z" {...s} />;
    case 'side': return <path d="M-102 -4q-16 -112 96 -112q112 -4 110 108q-10 -44 -34 -58q-70 14 -112 -16q-46 14 -60 78z" {...s} />;
    case 'long': return <path d="M-104 74q-20 -186 104 -186t104 186q-30 -20 -26 -104q-60 0 -84 -40q-30 40 -72 42q4 80 -26 102z" {...s} />;
    case 'bun': return <g><circle cy={-126} r={34} {...s} /><path d="M-101 -10q-8 -98 101 -98t101 98q-20 -46 -101 -48t-101 48z" {...s} /></g>;
    case 'curly': return <path d="M-98 2q-34 -20 -14 -48q-16 -34 20 -46q8 -36 44 -28q22 -26 50 -4q34 -14 48 18q38 4 30 44q26 26 -4 58q-10 -42 -34 -52q-30 12 -52 0q-26 14 -50 2q-30 16 -38 56z" {...s} />;
    case 'balding': return <path d="M-101 12q-14 -50 12 -72q-2 30 8 40zM101 12q14 -50 -12 -72q2 30 -8 40z" {...s} />;
    default: return null;
  }
};
const Hat = ({k, c}: {k: string; c?: string}) => {
  const s = {stroke: INK, strokeWidth: 6, strokeLinejoin: 'round' as const};
  switch (k) {
    case 'chef': return <g {...s} fill="#fff"><path d="M-74 -66q-62 -24 -44 -76q14 -36 54 -28q24 -40 64 -40t64 40q40 -8 54 28q18 52 -44 76z" /><path d="M-78 -76q78 -24 156 0v34q-78 -24 -156 0z" /><path d="M-34 -108v-26M8 -112v-30M46 -106v-24" strokeWidth={4} stroke="#b9c0cc" /></g>;
    case 'cap': return <g {...s} fill={c ?? '#3466c2'}><path d="M-98 -36q-4 -80 98 -80t98 80q-98 -28 -196 0z" /><path d="M-6 -48q90 -8 132 22q-70 4 -132 -2z" /></g>;
    case 'hardhat': return <g {...s} fill={c ?? '#f5c542'}><path d="M-96 -42q0 -82 96 -82t96 82z" /><path d="M-116 -46h232v18h-232z" /><path d="M-14 -124h28v74h-28z" /></g>;
    case 'crown': return <path d="M-74 -70l-12 -78l46 34l40 -56l40 56l46 -34l-12 78q-74 -20 -148 0z" fill="#f5c542" {...s} />;
    case 'headphones': return <g {...s} fill={c ?? '#3b3f4a'}><path d="M-104 -8q0 -108 104 -108t104 108" fill="none" strokeWidth={26} /><path d="M-104 -8q0 -108 104 -108t104 108" fill="none" stroke="#5b6070" strokeWidth={14} /><rect x={-126} y={-34} width={38} height={72} rx={16} /><rect x={88} y={-34} width={38} height={72} rx={16} /></g>;
    case 'grad': return <g {...s} fill="#2b2f3a"><path d="M-70 -70q70 -26 140 0v-34h-140z" /><path d="M0 -156l130 42l-130 40l-130 -40z" /><path d="M96 -112v56" stroke="#f5c542" strokeWidth={7} /></g>;
    default: return null;
  }
};
export const HAIR = ['none', 'tuft', 'short', 'side', 'long', 'bun', 'curly', 'balding'], HATS = ['chef', 'cap', 'hardhat', 'crown', 'headphones', 'grad'];

/** One character, feet at 0,0, about 540 units tall. `c` is the look (from the board's cast) plus what they do in this scene */
export const Actor = ({c, f, fps, seed = 0}: {c: any; f: number; fps: number; seed?: number}) => {
  const t = f / fps; const list: any[] = [{at: 0, pose: c.pose ?? 'stand', mood: c.mood, hold: c.hold}, ...(c.poses ?? [])]; let i = 0; while (i + 1 < list.length && t >= list[i + 1].at) i++;
  const now = {...list[i], pose: list[i].pose ?? list[Math.max(0, i - 1)].pose}, was = list[Math.max(0, i - 1)]; const k = i ? p(f, now.at * fps, 9, io) : 1; const seen = list.slice(0, i + 1).reverse();
  const mood = seen.find((q) => q.mood)?.mood ?? 'calm', hold = seen.find((q) => q.hold !== undefined)?.hold; const back = c.view === 'back';
  const wd = (c.walkDur ?? 2.2) * fps, walking = !!c.walk && f < wd; let a = lerp(POSE[was.pose] ?? POSE.stand, POSE[now.pose] ?? POSE.stand, k); const w = Math.sin(t * 8.5);
  if (walking) a = [0, 26 * w, 26 * w + 12, 26 * w - 4, 26 * w - 12, -20 * w, -20 * w - Math.max(0, w) * 22, 20 * w, 20 * w + Math.min(0, w) * 22, -Math.abs(Math.cos(t * 8.5)) * 9];
  const br = Math.sin(t * 2.2 + seed) * 2.6; const busy = now.pose === 'work' && !walking ? Math.sin(t * 9 + seed) * 7 : 0; const hop = now.pose === 'cheer' ? -Math.abs(Math.sin(t * 5.5)) * 16 : 0; const sit = now.pose === 'sit';
  const top = c.top ?? '#e2703a', kind = c.wear ?? 'hoodie', skin = c.skin ?? '#f3cda5', pants = c.pants ?? '#3d4a6b', shoe = c.shoes ?? '#2c2a33'; const Y = a[9] + hop; const hy = -172 + Y, sy = -314 + Y + br * 0.6;
  const out = {stroke: INK, strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const, fill: 'none'};
  const leg = (x: number, q: number, r: number) => {if (sit) {const d = x > 0 ? 1 : -1; return <g key={x}><path d={`M${x} ${hy - 6} L${x + d * 34} ${hy + 14} L${x + d * 30} -16`} {...out} strokeWidth={60} /><path d={`M${x} ${hy - 6} L${x + d * 34} ${hy + 14} L${x + d * 30} -16`} {...out} stroke={pants} strokeWidth={48} /><path d={`M${x + d * 30 - 26} 0q0 -30 26 -30t30 30z`} {...out} strokeWidth={6} fill={shoe} /></g>;}
    const m = at([x, hy], q, 80), n = at(m, r, Math.max(40, 78 + (walking ? 0 : Y * 0.6))); return <g key={x}><path d={`M${x} ${hy} L${m} L${n}`} {...out} strokeWidth={56} /><path d={`M${x} ${hy} L${m} L${n}`} {...out} stroke={pants} strokeWidth={44} /><path d={`M${n[0] - 26} ${n[1] + 14}q-2 -32 24 -32t34 32z`} {...out} strokeWidth={6} fill={shoe} /></g>;};
  const arm = (x: number, q: number, r: number) => {const o = [x, sy + 20], m = at(o, q, 74), n = at(m, r, 64), h = at(m, r, 84); const bare = kind === 'tee' || kind === 'apron';
    return {h, el: <g key={'a' + x}><path d={`M${o} L${m} L${n}`} {...out} strokeWidth={48} /><circle cx={h[0]} cy={h[1]} r={23} fill={skin} stroke={INK} strokeWidth={6} /><path d={`M${o} L${m} L${n}`} {...out} stroke={bare ? skin : top} strokeWidth={36} />{bare && <><path d={`M${o} L${at(o, q, 40)}`} {...out} strokeWidth={56} /><path d={`M${o} L${at(o, q, 40)}`} {...out} stroke={top} strokeWidth={44} /></>}</g>};};
  const R = arm(54, a[1] + br * 0.5, a[2] + busy), Lf = arm(-54, a[3] - br * 0.5, a[4] + busy); const over = OVER.has(now.pose) && !back && !walking;
  const dip = now.pose === 'sad' || mood === 'sad' ? 10 : 0; const hx = 0, hc = sy - 104 + dip; const lk = seen.find((q) => q.look !== undefined)?.look ?? c.look ?? 0, ld = seen.find((q) => q.lookY !== undefined)?.lookY ?? c.lookY ?? (now.pose === 'phone' || now.pose === 'work' ? 0.6 : 0); const fx = lk * 26, fy = ld * 14 + dip * 0.6;
  const bl = (t + seed * 1.7) % 3.7 < 0.12 ? 0.1 : mood === 'tired' ? 0.5 : 1; const wide = mood === 'shock' || mood === 'scared'; const talk = c.talk ? Math.abs(Math.sin(t * 12)) * (0.4 + 0.6 * Math.abs(Math.sin(t * 2.7))) : 0;
  const brow: Record<string, number[]> = {calm: [0, 0], happy: [-4, 0], proud: [-3, 0], sad: [0, -12], tired: [4, -6], angry: [8, 13], shock: [-14, 0], scared: [-10, -12]}; const [by, bt] = brow[mood] ?? [0, 0];
  const mouth: Record<string, any> = {calm: 'M-17 42h34', happy: 'M-28 34q28 34 56 0', proud: 'M-20 42q24 10 38 -8', sad: 'M-22 50q22 -22 44 0', tired: 'M-18 45q18 -7 36 0', angry: 'M-22 48q22 -14 44 0', shock: 'M-15 48a15 19 0 1 0 30 0a15 19 0 1 0 -30 0', scared: 'M-26 46q9 -12 17 0t17 0t17 0'};
  const heldAt = over || now.pose === 'cheer' || now.pose === 'give' || now.pose === 'point' ? (['hold', 'work', 'sit'].includes(now.pose) ? [(R.h[0] + Lf.h[0]) / 2, (R.h[1] + Lf.h[1]) / 2 - 12] : R.h) : R.h;
  const held = hold && !back ? <g transform={`translate(${heldAt[0]} ${heldAt[1] - (now.pose === 'carry' || now.pose === 'cheer' ? 30 : 6)}) scale(${pop(f - (i ? now.at * fps : 0), fps, 0)})`}><Held n={hold} /></g> : null;
  const collar = sy + 6; const line = {fill: 'none', stroke: INK, strokeWidth: 5, strokeLinecap: 'round' as const};
  const torso = `M-60 ${sy + 6}q60 -26 120 0q10 60 2 ${hy - sy + 16}q-62 18 -124 0q-8 ${-(hy - sy) * 0.45} 2 ${-(hy - sy) - 16}z`;
  return <g><ellipse cx={0} cy={4} rx={sit ? 100 : 88 + hop} ry={13} fill="#120c1c" opacity={0.26} />
    {!back && c.hair === 'long' && <path d={`M-104 ${hc + 20}q-12 90 0 130q104 30 208 0q12 -40 0 -130z`} fill={shade(c.hairColor ?? '#4a2f23')} stroke={INK} strokeWidth={6} />}
    {leg(-28, a[7], a[8])}{leg(28, a[5], a[6])}{!over && <>{Lf.el}{R.el}</>}
    <path d={torso} fill={kind === 'suit' ? '#fff' : top} stroke={INK} strokeWidth={6} strokeLinejoin="round" /><path d={`M34 ${sy + 2}q36 0 28 ${hy - sy + 16}q-26 9 -40 8q22 -60 12 ${-(hy - sy) - 20}z`} fill="#1a1030" opacity={0.13} />
    {!back && kind === 'hoodie' && <g {...line}><path d={`M-44 ${collar}q44 40 88 0`} strokeWidth={8} /><path d={`M-16 ${collar + 20}v34M16 ${collar + 20}v28`} stroke="#fff" /><path d={`M-38 ${hy + 8}l10 -44h56l10 44`} /></g>}
    {!back && kind === 'suit' && <g stroke={INK} strokeWidth={6} strokeLinejoin="round"><path d={`M-60 ${sy + 6}q26 -12 40 -12l22 ${hy - sy - 26}l-2 48q-34 4 -62 -6q-6 -60 2 ${-(hy - sy) - 14}z`} fill={top} /><path d={`M60 ${sy + 6}q-26 -12 -40 -12l-22 ${hy - sy - 26}l2 48q34 4 62 -6q8 -60 -2 ${-(hy - sy) - 14}z`} fill={top} /><path d={`M-9 ${collar + 2}h18l-4 16l9 58l-14 18l-14 -18l9 -58z`} fill={c.tie ?? '#b8323a'} strokeWidth={5} /></g>}
    {!back && kind === 'coat' && <g {...line}><path d={`M-30 ${collar - 2}l34 34l26 -36M6 ${collar + 30}v${hy - sy - 26}`} />{[0, 1, 2].map((q) => [-22, 34].map((x) => <circle key={x + '-' + q} cx={x} cy={collar + 56 + q * 32} r={5} fill={INK} />))}</g>}
    {!back && kind === 'apron' && <g stroke={INK} strokeWidth={6} strokeLinejoin="round"><path d={`M-34 ${collar + 30}h68l22 40q8 40 0 ${hy - sy - 34}q-56 14 -112 0q-8 -50 0 ${-(hy - sy) + 34}z`} fill={c.apron ?? '#f4f1ea'} /><path d={`M-34 ${collar + 30}l-6 -30M34 ${collar + 30}l6 -30`} fill="none" /><path d={`M-26 ${hy - 26}h52v22h-52z`} fill="none" strokeWidth={4} /></g>}
    {!back && kind === 'shirt' && <g {...line}><path d={`M-28 ${collar - 4}l28 26l28 -26M0 ${collar + 22}v${hy - sy - 16}`} /></g>}
    {now.pose === 'crossed' && over && <>{Lf.el}{R.el}</>}
    <g transform={`translate(${hx} ${hc}) rotate(${(now.pose === 'think' ? 5 : 0) + br * 0.5 + (walking ? w * 2.5 : 0) + lk * 2})`}>
      {[-1, 1].map((d) => <ellipse key={d} cx={d * 98 - lk * 12} cy={10} rx={17} ry={22} fill={skin} stroke={INK} strokeWidth={6} />)}
      <ellipse rx={99} ry={102} fill={skin} stroke={INK} strokeWidth={6} /><path d="M52 -84q50 44 38 118q-14 46 -62 60q58 -76 24 -178z" fill="#1a1030" opacity={0.1} />
      {!back && <g transform={`translate(${fx} ${fy})`}>
        {(mood === 'happy' || mood === 'proud') && [-58, 58].map((x) => <ellipse key={x} cx={x} cy={32} rx={14} ry={8} fill="#ef7f6d" opacity={0.45} />)}
        {[-34, 34].map((x) => <g key={x}>{wide ? <><ellipse cx={x} cy={2} rx={20} ry={24 * Math.max(bl, 0.2)} fill="#fff" stroke={INK} strokeWidth={5} /><circle cx={x + lk * 6} cy={3} r={7 * Math.max(bl, 0.3)} fill={INK} /></> : <><ellipse cx={x} cy={2} rx={10} ry={15 * bl} fill={INK} />{bl > 0.8 && <circle cx={x + 3} cy={-4} r={3.4} fill="#fff" />}</>}
          <path d={`M${x - 17} ${-34 + by + (x < 0 ? -bt : bt)}L${x + 17} ${-34 + by + (x < 0 ? bt : -bt)}`} stroke={INK} strokeWidth={7} strokeLinecap="round" /></g>)}
        {mood === 'tired' && [-34, 34].map((x) => <path key={x} d={`M${x - 14} 20q14 8 28 0`} fill="none" stroke={INK} strokeWidth={3} opacity={0.5} />)}
        {talk > 0.15 ? <ellipse cy={46} rx={15} ry={4 + talk * 15} fill="#7c2f35" stroke={INK} strokeWidth={5} /> : <path d={mouth[mood] ?? mouth.calm} fill={mood === 'shock' ? '#7c2f35' : 'none'} stroke={INK} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" />}
        {c.glasses && <g fill="none" stroke={INK} strokeWidth={6}><circle cx={-35} cy={2} r={27} /><circle cx={35} cy={2} r={27} /><path d="M-8 0h16" /></g>}
        {c.beard && <path d="M-74 26q4 72 74 74t74 -74q-24 10 -40 -2q-34 -10 -68 0q-16 12 -40 2z" fill={c.hairColor ?? '#4a2f23'} stroke={INK} strokeWidth={5} opacity={0.96} />}
        {c.beard && <path d={mood === 'happy' || mood === 'proud' ? 'M-20 46q20 18 40 0' : mood === 'angry' || mood === 'sad' ? 'M-18 54q18 -12 36 0' : 'M-16 50h32'} fill="none" stroke="#e79a86" strokeWidth={8} strokeLinecap="round" />}</g>}
      <Hair k={c.hair ?? 'tuft'} c={c.hairColor ?? '#4a2f23'} back={back} />{c.hat && <Hat k={c.hat} c={c.hatColor} />}
      {(c.sweat || mood === 'scared') && !back && [0, 1].map((q) => {const z = (t * 0.7 + q * 0.5) % 1; return <path key={q} d={`M${q ? 74 : -70} ${-50 + z * 74}q-9 15 0 21q9 -6 0 -21z`} fill="#8fd4ff" stroke={INK} strokeWidth={3} opacity={1 - z} />;})}</g>
    {now.pose !== 'crossed' && over && <>{Lf.el}{held}{R.el}</>}{(!over || now.pose === 'crossed') && held}</g>;
};
export const ACTS = Object.keys(POSE);
