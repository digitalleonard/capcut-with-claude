import {AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Chat, Lean, Receipt, Timeline, Wall} from './App';
import {Backdrop, Finish} from './Backdrop';
import {Bars, Checklist, Compare, Flow, LineChart, PriceChart, Progress, WorldMap} from './Data';
import {Icons} from './Icon';
import {Obj3D} from './Objects3D';
import {Arrow, Blob, Browser, Burst, Cta, Cursor, Footage, IconTile, LowerThird, Orbit, Phone, Pic, Prompt, Scribble, StepCard, Terminal} from './Process';
import {Speaker} from './Speaker';
import {Stick} from './Stick';
import {Chip, Counter, Ghost, Headline} from './Text';
import {Level, Toon} from './Toon';
import {Walk} from './Walk';
import {alpha, getLook, in4, io, Look, mix, out5, p, pop} from './theme';
import type {Board, El, SceneT} from './types';

const REG: Record<string, any> = {headline: Headline, ghost: Ghost, chip: Chip, counter: Counter, obj3d: Obj3D, line: LineChart, price: PriceChart, bars: Bars, checklist: Checklist, compare: Compare, flow: Flow, map: WorldMap, progress: Progress,
  phone: Phone, browser: Browser, prompt: Prompt, terminal: Terminal, cursor: Cursor, arrow: Arrow, scribble: Scribble, orbit: Orbit, image: Pic, icon: IconTile, blob: Blob, step: StepCard, lowerthird: LowerThird, cta: Cta, footage: Footage, burst: Burst, stick: Stick, walk: Walk, toon: Toon, level: Level, chat: Chat, timeline: Timeline, wall: Wall, receipt: Receipt};
const FULL = new Set(['map', 'cursor', 'arrow', 'burst', 'toon', 'level']); // these place themselves in frame coordinates
const SELF = new Set(['headline', 'counter', 'chip', 'step', 'lowerthird', 'cta', 'flow', 'checklist', 'bars', 'compare', 'ghost', 'orbit', 'blob', 'scribble', 'obj3d', 'stick']); // these animate themselves in

const Item = ({e, L, u, f: sf}: {e: El; L: Look; u: number; f: number}) => {
  const {fps, width: W} = useVideoConfig(); const f = sf - Math.round(e.at * fps); if (f < 0) return null; if (e.out != null && sf > e.out * fps + 8) return null;
  const C = REG[e.type]; if (!C) return null; const ex = e.out != null ? p(sf, e.out * fps, 8, in4) : 0;
  const raw = <C e={e} L={L} u={u} f={f} />; const body = e.angles?.length ? <Lean angles={e.angles} at={e.at} f={f} u={u} soft={e.soft} L={L}>{raw}</Lean> : raw;
  if (FULL.has(e.type) || (e.type === 'footage' && e.w == null)) return <AbsoluteFill style={{opacity: 1 - ex}}>{body}</AbsoluteFill>;
  const kind = e.enter ?? (SELF.has(e.type) ? 'none' : 'rise'); const t = p(f, 0, 20), s = pop(f, fps); const D = 1.1 * W;
  const inn = kind === 'pop' ? `scale(${s})` : kind === 'left' ? `translateX(${-(1 - t) * D}px)` : kind === 'right' ? `translateX(${(1 - t) * D}px)` : kind === 'up' ? `translateY(${(1 - t) * D}px)` : kind === 'down' ? `translateY(${-(1 - t) * D}px)` : kind === 'rise' ? `translateY(${(1 - t) * 130 * u}px) scale(${mix(t, 0.9, 1)})` : '';
  const fl = e.float ? `translateY(${Math.sin(f / 22 + (e.x ?? 0)) * 11 * u}px) rotate(${Math.sin(f / 31) * 1.3}deg)` : '';
  return <div style={{position: 'absolute', left: `${e.x ?? 50}%`, top: `${e.y ?? 50}%`, width: 'max-content', opacity: (kind === 'rise' ? Math.min(1, t * 1.4) : 1) * (1 - ex), filter: ex > 0 ? `blur(${ex * 14 * u}px)` : kind === 'rise' && t < 0.98 ? `blur(${(1 - t) * 12 * u}px)` : undefined,
    transform: `translate(${e.type === 'headline' && e.align === 'left' ? '0' : '-50%'}, -50%) ${inn} ${fl} rotate(${e.rotate ?? 0}deg) scale(${mix(ex, 1, 0.92)})`}}>{body}</div>;
};

const Scene = ({sc, b, first, last, nextT}: {sc: SceneT; b: Board; first: boolean; last: boolean; nextT?: string}) => {
  const f = useCurrentFrame(); const {fps, width: W, height: H} = useVideoConfig(); const u = Math.min(W, H) / 1080; const len = Math.round((sc.end - sc.start) * fps);
  const L = getLook(sc.look ?? b.look, sc.tint, sc.accent ?? b.accent, sc.invert); const cam = sc.camera ?? 'push'; const T = p(f, 0, len, (x: number) => x); const E = cam === 'still' ? 1 : mix(p(f, 0, 24), 1.07, 1);
  const talk = b.video && !!sc.spots?.length; const all = talk && sc.spots!.every((k) => k.full); const some = talk && (sc.spots!.some((k) => k.full) || sc.spotFrom?.full);
  const over = !!all && (!sc.spotFrom || sc.spotFrom.full);
  const tin = sc.transition ?? 'blur', tout = nextT ?? 'blur'; let tf = '', bl = 0, op = 1; const a = first ? 1 : p(f, 0, 11), z = last ? 0 : p(f, len - 7, 7, in4);
  const mv = (k: string, q: number, dir: number) => {if (k === 'blur') {bl += q * 26; tf += ` scale(${1 + 0.05 * q})`;} else if (k === 'whip') {bl += q * 9; tf += ` translateX(${-dir * q * 62}%)`;} else if (k === 'whipup') {bl += q * 9; tf += ` translateY(${-dir * q * 62}%)`;} else if (k === 'glide') {/* the speaker carries the cut */} else if (k === 'zoom') {bl += q * 14; tf += ` scale(${1 + q * (dir > 0 ? 1.3 : 0.4)})`;}};
  if (a < 1) mv(tin, 1 - a, -1); if (z > 0) mv(tout, z, 1);
  const camS = cam === 'pull' ? mix(T, 1.09, 1) : cam === 'none' || cam === 'still' ? 1 : mix(T, 1, cam === 'push' ? 1.09 : 1.05); const camX = cam === 'left' ? mix(T, 1.8, -1.8) : cam === 'right' ? mix(T, -1.8, 1.8) : 0; const camY = cam === 'drift' ? mix(T, 1.2, -1.2) : 0;
  const move = {transform: `scale(${camS * E}) translate(${camX}%, ${camY}%)`};
  const onVideo: Look = {...L, ink: '#fff', soft: '#E3E3E6', accent: L.dark || L.accent === '#FFFFFF' ? L.accent : `color-mix(in oklab, ${L.accent} 72%, white)`, shade: true};
  const filled = (x: El) => !!talk && !![...sc.spots!].reverse().find((k) => k.at <= x.at + 0.1)?.full;
  const list = (behind: boolean) => sc.elements.filter((x) => !!x.behind === behind).map((x, i) => <Item key={i} e={x} L={x.behind ? L : ['headline', 'counter'].includes(x.type) && filled(x) ? onVideo : L} u={u} f={f} />); const fade = nextT === 'glide' && !last ? 1 - p(f, len - 8, 8, in4) : 1;
  const clear = !!b.overlay && over && !sc.matteSrc; // only the graphics; CapCut shows the footage underneath
  return <AbsoluteFill style={{background: clear ? undefined : L.bg, overflow: 'hidden'}}><AbsoluteFill style={{transform: tf || undefined, filter: bl > 0.3 ? `blur(${bl * u}px)` : undefined, opacity: op}}>
    {over ? <>{!clear && <Speaker v={b.video} sc={sc} L={L} u={u} />}<AbsoluteFill style={{opacity: fade}}>{list(true)}</AbsoluteFill>{sc.matteSrc && <Speaker v={b.video} sc={sc} L={L} u={u} matte />}</>
      : <><Backdrop L={L} kind={sc.backdrop} seed={sc.id} /><AbsoluteFill style={{...move, opacity: fade}}>{list(true)}</AbsoluteFill>{talk && <Speaker v={b.video} sc={sc} L={L} u={u} />}</>}
    <AbsoluteFill style={over ? {opacity: fade} : {...(some ? {} : move), opacity: fade}}>{list(false)}</AbsoluteFill>{!over && !some && cam !== 'still' && <Finish L={L} />}</AbsoluteFill></AbsoluteFill>;
};

/** Wipes cover the whole frame at the exact cut, so the cut itself is never seen */
const Wipe = ({kind, L}: {kind: string; L: Look}) => {
  const f = useCurrentFrame(); const {width: W, height: H} = useVideoConfig(); const R = Math.hypot(W, H); const c = L.accent === '#FFFFFF' ? L.bg : L.accent; const a = p(f, 0, 9, io), z = p(f, 10, 10, io);
  if (kind === 'circle') return <AbsoluteFill><div style={{position: 'absolute', left: '50%', top: '50%', width: R * 1.05, height: R * 1.05, borderRadius: '50%', background: z > 0 ? 'transparent' : c, border: z > 0 ? `${(1 - z) * R * 0.53}px solid ${c}` : undefined, boxSizing: 'border-box', transform: `translate(-50%,-50%) scale(${a})`}} /></AbsoluteFill>;
  if (kind === 'flash') return <AbsoluteFill style={{background: '#fff', opacity: f < 10 ? p(f, 5, 5) : 1 - p(f, 10, 9)}} />;
  const x = mix(a, -130, 0) + mix(z, 0, 130); // ribbon: three offset diagonal bands
  return <AbsoluteFill style={{overflow: 'hidden'}}>{[0, 1, 2].map((i) => <div key={i} style={{position: 'absolute', inset: '-60% -45%', background: i === 1 ? `linear-gradient(90deg, ${alpha('#000', 0.12)}, transparent 40%, ${alpha('#fff', 0.18)}), ${c}` : i ? L.ink : L.card, transform: `rotate(24deg) translateX(${x * (i === 1 ? 1 : i ? 1.12 : 0.92)}%)`, zIndex: i === 1 ? 2 : 1}} />)}</AbsoluteFill>;
};

/** Fixed groups of up to 5 words. Shown over the speaker; captions:"all" shows them everywhere */
const Captions = ({b}: {b: Board}) => {
  const f = useCurrentFrame(); const {fps, width: W, height: H} = useVideoConfig(); const u = Math.min(W, H) / 1080; const t = f / fps; const now = b.scenes.find((x) => t >= x.start && t < x.end); const L = getLook(b.look, undefined, now?.accent ?? b.accent); const groups: number[][] = []; const port = H > W;
  const sc = b.scenes.find((x) => t >= x.start && t < x.end); if ((b.captions as any) === 'speaker' && !sc?.spots?.some((k) => k.full)) return null; if (sc?.captions === false) return null;
  b.words.forEach((w, i) => {if (!w.w) return; const g = groups[groups.length - 1]; const pr = b.words[i - 1]; if (!g || g.length >= (port ? 4 : 6) || /[.,!?]$/.test(pr?.w ?? '') || w.s - (pr?.e ?? 0) > 0.5) groups.push([i]); else g.push(i);});
  const gi = groups.findIndex((g, i) => t >= b.words[g[0]].s - 0.05 && t < (groups[i + 1] ? Math.min(b.words[groups[i + 1][0]].s - 0.05, b.words[g[g.length - 1]].e + 0.7) : 1e9)); if (gi < 0) return null; const g = groups[gi]; const st = pop(f - (b.words[g[0]].s - 0.05) * fps, fps);
  return <div style={{position: 'absolute', left: 0, right: 0, bottom: H * (port ? 0.2 : 0.04), display: 'flex', justifyContent: 'center'}}><div style={{display: 'flex', gap: 4 * u, padding: `${10 * u}px ${16 * u}px`, borderRadius: 22 * u, background: 'rgba(8,8,10,.72)', transform: `scale(${mix(st, 0.9, 1)})`}}>{g.map((i) => {const on = t >= b.words[i].s - 0.03 && (i === g[g.length - 1] || t < b.words[g[g.indexOf(i) + 1]].s - 0.03); return <span key={i} style={{fontFamily: 'Inter', fontWeight: 800, letterSpacing: '-0.03em', whiteSpace: 'nowrap', fontSize: (port ? 58 : 46) * u, lineHeight: 1.15, padding: `${5 * u}px ${13 * u}px`, borderRadius: 13 * u, color: on && L.dark && L.accent !== '#FF2323' ? '#0b0b0c' : '#fff', background: on ? L.accent : 'transparent'}}>{b.words[i].w}</span>;})}</div></div>;
};

export const Main = (b: Board & {icons?: any}) => {
  const {fps} = useVideoConfig(); const F = (s: number) => Math.round(s * fps);
  return <Icons.Provider value={b.icons ?? {}}><AbsoluteFill style={{background: b.overlay ? undefined : '#000'}}>
    {b.scenes.map((s, i) => <Sequence key={s.id} from={F(s.start)} durationInFrames={Math.max(1, F(s.end) - F(s.start))} name={s.id}><Scene sc={s} b={b} first={i === 0} last={i === b.scenes.length - 1} nextT={b.scenes[i + 1]?.transition ?? 'blur'} /></Sequence>)}
    {b.scenes.map((s, i) => i > 0 && ['ribbon', 'circle', 'flash'].includes(s.transition ?? '') && <Sequence key={'w' + s.id} from={F(s.start) - 10} durationInFrames={21} name={'wipe'}><Wipe kind={s.transition!} L={getLook(s.look ?? b.look, s.tint, s.accent ?? b.accent, s.invert)} /></Sequence>)}
    {b.captions && <Captions b={b} />}
    {b.watermark && <div style={{position: 'absolute', bottom: 28, right: 40, fontFamily: 'Inter', fontWeight: 800, fontSize: 24, color: '#fff', mixBlendMode: 'difference', opacity: 0.45}}>{b.watermark}</div>}
    {b.voice && <Audio src={staticFile(b.voice)} />}
    {b.music && <Audio loop src={staticFile(b.music.src)} volume={b.music.volume ?? 0.09} />}
    {b.sfx.map((s, i) => <Sequence key={'s' + i} from={Math.max(0, F(s.at))} durationInFrames={F(2.5)} name={'sfx ' + s.name}><Audio src={staticFile(`sfx/${s.name}.wav`)} volume={s.volume ?? 0.3} /></Sequence>)}
  </AbsoluteFill></Icons.Provider>;
};
