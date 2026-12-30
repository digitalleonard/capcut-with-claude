import {geoMercator, geoPath} from 'd3-geo';
import {feature} from 'topojson-client';
import world from 'world-atlas/countries-110m.json';
import {interpolate, useVideoConfig} from 'remotion';
import {alpha, io, mix, p, pop} from './theme';
import {Glyph} from './Icon';
import type {P} from './Text';

const UP = '#16C784', DOWN = '#EA3943';
const cardS = (L: any, u: number) => ({background: L.card, borderRadius: 34 * u, boxShadow: L.dark ? `0 0 0 ${2 * u}px ${alpha(L.ink, 0.12)}, 0 ${30 * u}px ${80 * u}px rgba(0,0,0,.5)` : `0 ${30 * u}px ${70 * u}px rgba(20,20,40,.18)`});
/** seconds (scene time) of item i -> frames since this element appeared */
export const itemF = (e: any, it: any, i: number, fps: number) => (it?.at != null ? (it.at - e.at) * fps : 8 + i * 9);

export const LineChart = ({e, L, u, f}: P) => {
  const W = (e.w ?? 900) * u, H = (e.h ?? 520) * u; const d: number[] = e.data ?? (e.trend === 'down' ? [92, 80, 84, 60, 66, 42, 30, 12] : [10, 24, 20, 42, 36, 60, 72, 96]);
  const lo = Math.min(...d), hi = Math.max(...d); const c = e.color ?? (e.trend === 'down' ? DOWN : e.trend === 'up' ? UP : L.accent); const pad = 60 * u;
  const pt = d.map((v, i) => [pad + (i / (d.length - 1)) * (W - 2 * pad), H - pad - ((v - lo) / (hi - lo || 1)) * (H - 2 * pad)]);
  const t = p(f, 6, 40, io); const at = t * (d.length - 1); const i = Math.min(d.length - 2, Math.floor(at)); const hx = mix(at - i, pt[i][0], pt[i + 1][0]), hy = mix(at - i, pt[i][1], pt[i + 1][1]);
  const path = 'M' + [...pt.slice(0, i + 1), [hx, hy]].map((q) => q.join(' ')).join(' L');
  return <div style={{width: W, height: H, ...cardS(L, u), position: 'relative'}}><svg width={W} height={H} style={{overflow: 'visible'}}>
    {[0, 1, 2, 3].map((k) => <line key={k} x1={pad} x2={pad + (W - 2 * pad) * p(f, k * 2, 18)} y1={pad + (k / 3) * (H - 2 * pad)} y2={pad + (k / 3) * (H - 2 * pad)} stroke={alpha(L.cardInk, 0.14)} strokeWidth={2 * u} />)}
    <path d={`${path} L${hx} ${H - pad} L${pad} ${H - pad} Z`} fill={alpha(c, 0.16)} /><path d={path} fill="none" stroke={c} strokeWidth={9 * u} strokeLinejoin="round" strokeLinecap="round" style={{filter: `drop-shadow(0 0 ${14 * u}px ${alpha(c, 0.7)})`}} />
    <circle cx={hx} cy={hy} r={(15 + 3 * Math.sin(f / 4)) * u} fill={c} /><circle cx={hx} cy={hy} r={6 * u} fill="#fff" /></svg>
    {e.title && <div style={{position: 'absolute', left: pad, top: 14 * u, fontFamily: 'Inter', fontWeight: 800, fontSize: 32 * u, color: L.cardInk}}>{e.title}</div>}</div>;
};
/** Price chart: candles plus optional support / resistance / entry / tp / sl levels */
export const PriceChart = ({e, L, u, f}: P) => {
  const {fps} = useVideoConfig(); const W = (e.w ?? 1100) * u, H = (e.h ?? 620) * u; const lv = e.levels ?? [];
  const cs: number[][] = e.candles ?? [[40, 46, 37, 48], [46, 42, 39, 49], [42, 50, 41, 53], [50, 47, 44, 52], [47, 38, 35, 48], [38, 41, 35, 44], [41, 36, 34, 43], [36, 45, 35, 47], [45, 52, 44, 55], [52, 50, 47, 56], [50, 61, 49, 63], [61, 70, 59, 73]];
  const all = [...cs.flatMap((c) => [c[2], c[3]]), ...lv.map((x: any) => x.price)]; const lo = Math.min(...all), hi = Math.max(...all); const pad = 54 * u; const PW = W - 2 * pad - (lv.length ? 170 * u : 0);
  const y = (v: number) => H - pad - ((v - lo) / (hi - lo || 1)) * (H - 2 * pad); const cw = PW / cs.length;
  const col: any = {tp: UP, sl: DOWN, entry: '#3D8BFF', support: UP, resistance: DOWN};
  return <div style={{width: W, height: H, ...cardS(L, u)}}><svg width={W} height={H}>
    {cs.map(([o, c, l, h], i) => {const t = p(f, 4 + i * 3, 10); const x = pad + (i + 0.5) * cw; const k = c >= o ? UP : DOWN; const mid = y((o + c) / 2); return <g key={i} opacity={t} transform={`translate(0 ${mid * (1 - t)}) scale(1 ${t})`}><line x1={x} x2={x} y1={y(h)} y2={y(l)} stroke={k} strokeWidth={3 * u} /><rect x={x - cw * 0.32} width={cw * 0.64} y={y(Math.max(o, c))} height={Math.max(4 * u, Math.abs(y(o) - y(c)))} fill={k} rx={3 * u} /></g>;})}
    {lv.map((v: any, i: number) => {const t = p(f, itemF(e, v, i, fps) + (v.at == null ? 30 : 0), 16); const k = v.color ?? col[v.kind] ?? L.accent; const yy = y(v.price); return t > 0 && <g key={i}><line x1={pad} x2={mix(t, pad, W - pad - 165 * u)} y1={yy} y2={yy} stroke={k} strokeWidth={4 * u} strokeDasharray={`${14 * u} ${9 * u}`} /><g opacity={p(t, 0.6, 0.4)}><rect x={W - pad - 160 * u} y={yy - 25 * u} width={175 * u} height={50 * u} rx={11 * u} fill={k} /><text x={W - pad - 72 * u} y={yy + 10 * u} textAnchor="middle" fill="#fff" fontFamily="Inter" fontWeight={800} fontSize={27 * u}>{v.label}</text></g></g>;})}</svg></div>;
};
export const Bars = ({e, L, u, f}: P) => {
  const {fps} = useVideoConfig(); const W = (e.w ?? 860) * u, H = (e.h ?? 520) * u; const items = e.items; const hi = Math.max(...items.map((x: any) => x.value)); const pal = [alpha(L.accent, 0.45), L.accent];
  return <div style={{width: W, height: H, display: 'flex', alignItems: 'flex-end', gap: 30 * u}}>{items.map((x: any, i: number) => {const d = f - itemF(e, x, i, fps); const t = pop(d, fps); return <div key={i} style={{flex: 1, textAlign: 'center', fontFamily: 'Inter', fontWeight: 800, color: L.ink}}>
    <div style={{fontSize: 42 * u, opacity: p(d, 6, 8), marginBottom: 10 * u, fontVariantNumeric: 'tabular-nums', whiteSpace: 'nowrap'}}>{e.prefix ?? ''}{Math.round(x.value * p(d, 0, 20)).toLocaleString('en-US')}{e.suffix ?? ''}</div>
    <div style={{height: (H - 150 * u) * (x.value / hi) * t, borderRadius: `${16 * u}px ${16 * u}px 0 0`, background: `linear-gradient(${x.color ?? (x.hot || items.length === 1 ? pal[1] : pal[0])}, ${alpha(x.color ?? L.accent, x.hot ? 0.65 : 0.25)})`}} />
    <div style={{borderTop: `${4 * u}px solid ${L.ink}`, paddingTop: 12 * u, fontSize: 32 * u, fontWeight: 400, whiteSpace: 'nowrap', opacity: p(d, 0, 10)}}>{x.label}</div></div>;})}</div>;
};
export const Checklist = ({e, L, u, f}: P) => {
  const {fps} = useVideoConfig(); const k = e.size ?? 1; return <div style={{display: 'flex', flexDirection: 'column', gap: 26 * u * k, ...(e.card ? {...cardS(L, u), padding: 48 * u} : {})}}>
    {e.title && <div style={{...L.key, color: L.accent, fontSize: 64 * u * k, borderBottom: `${4 * u}px solid ${alpha(L.ink, 0.25)}`, paddingBottom: 14 * u}}>{e.title}</div>}
    {e.items.map((it: any, i: number) => {const d = f - itemF(e, it, i, fps); const t = p(d, 0, 11); const s = pop(d, fps, 2); const no = it.mark === 'x'; return <div key={i} style={{display: 'flex', alignItems: 'center', gap: 24 * u * k, opacity: t, filter: t < 1 ? `blur(${(1 - t) * 8 * u}px)` : undefined, transform: `translateX(${(1 - t) * 40 * u}px)`}}>
      <div style={{width: 58 * u * k, height: 58 * u * k, borderRadius: 16 * u, background: no ? DOWN : it.mark === 'check' ? UP : alpha(L.accent, 0.16), display: 'grid', placeItems: 'center', transform: `scale(${s})`, flexShrink: 0}}><Glyph name={it.icon ?? (no ? 'x' : it.mark === 'check' ? 'check' : 'sparkle')} size={36 * u * k} color={no || it.mark === 'check' ? '#fff' : L.accent} /></div>
      <div style={{...(L.small.fontFamily === 'Caveat' ? L.small : {fontFamily: 'Inter', fontWeight: 400, letterSpacing: '-0.03em'}), fontSize: 52 * u * k, color: e.card ? L.cardInk : L.ink, whiteSpace: 'nowrap'}}>{it.text}</div></div>;})}</div>;
};
/** Left vs right comparison */
export const Compare = ({e, L, u: u0, f}: P) => {
  const {fps} = useVideoConfig(); const u = u0 * (e.size ?? 1); const W = (e.w ?? 1300) * u0; const vert = e.stack;
  return <div style={{display: 'flex', flexDirection: vert ? 'column' : 'row', gap: 40 * u, width: W, position: 'relative'}}>{[e.left, e.right].map((s: any, j: number) => {const d = f - (s.at != null ? (s.at - e.at) * fps : j * 10); const t = p(d, 0, 16); const good = j === 1; const c = good ? UP : DOWN; return <div key={j} style={{flex: 1, ...cardS(L, u), padding: 46 * u, opacity: t, transform: `translateX(${(1 - t) * (j ? 120 : -120) * u}px) rotate(${(1 - t) * (j ? 5 : -5)}deg)`, borderTop: `${10 * u}px solid ${c}`}}>
    <div style={{fontFamily: 'Inter', fontWeight: 800, letterSpacing: '-0.04em', fontSize: 54 * u, color: L.cardInk, marginBottom: 26 * u}}>{s.title}</div>
    {(s.points ?? []).map((x: string, i: number) => <div key={i} style={{display: 'flex', gap: 18 * u, alignItems: 'center', fontFamily: 'Inter', fontSize: 38 * u, color: L.cardInk, marginTop: 20 * u, opacity: p(d, 10 + i * 6, 10)}}><Glyph name={good ? 'check' : 'x'} size={40 * u} color={c} />{x}</div>)}</div>;})}
    <div style={{position: 'absolute', left: '50%', top: '50%', transform: `translate(-50%,-50%) scale(${pop(f, fps, 14)})`, background: L.accent, color: L.accent === '#FFFFFF' ? '#111' : '#fff', fontFamily: 'Inter', fontWeight: 800, fontSize: 36 * u, borderRadius: '50%', width: 96 * u, height: 96 * u, display: 'grid', placeItems: 'center'}}>VS</div></div>;
};
/** Connected process diagram */
export const Flow = ({e, L, u, f}: P) => {
  const {fps} = useVideoConfig(); const v = e.vertical; const n = e.nodes.length; const nw = (e.nodeW ?? (v ? 520 : 290)) * u;
  return <div style={{display: 'flex', flexDirection: v ? 'column' : 'row', alignItems: 'center'}}>{e.nodes.map((nd: any, i: number) => {const d = f - itemF(e, nd, i, fps) * (nd.at != null ? 1 : 1.5); const s = pop(d, fps); const line = p(d, -9, 10, io); const len = (v ? 60 : e.gap ?? 84) * u; return <div key={i} style={{display: 'flex', flexDirection: v ? 'column' : 'row', alignItems: 'center'}}>
    {i > 0 && <div style={{width: v ? 6 * u : len, height: v ? len : 6 * u, position: 'relative'}}><div style={{position: 'absolute', background: L.accent, borderRadius: 9, width: v ? '100%' : `${line * 100}%`, height: v ? `${line * 100}%` : '100%'}} />
      <div style={{position: 'absolute', width: 16 * u, height: 16 * u, borderRadius: 9 * u, background: L.ink, [v ? 'left' : 'top']: -5 * u, [v ? 'top' : 'left']: `${((f * 2.4 + i * 20) % 100)}%`, opacity: line === 1 ? 0.9 : 0} as any} /></div>}
    <div style={{width: nw, transform: `scale(${s})`, ...cardS(L, u), padding: `${30 * u}px ${18 * u}px`, display: 'flex', flexDirection: v ? 'row' : 'column', alignItems: 'center', gap: 18 * u, justifyContent: 'center', outline: nd.hot || i === n - 1 ? `${5 * u}px solid ${L.accent}` : undefined}}>
      <Glyph name={nd.icon ?? 'sparkles'} size={(v ? 58 : 84) * u} color={L.accent === '#FFFFFF' ? '#17171A' : L.accent} /><div style={{fontFamily: 'Inter', fontWeight: 800, letterSpacing: '-0.03em', fontSize: 36 * u, lineHeight: 1.1, color: L.cardInk, textAlign: 'center'}}>{nd.label}</div></div></div>;})}</div>;
};
const countries: any = feature(world as any, (world as any).objects.countries);
export const Countries = countries.features.map((c: any) => c.properties.name);
/** Real map (Natural Earth, public domain). Flies from the wide view to the country. */
export const WorldMap = ({e, L, u, f}: P) => {
  const {width: W, height: H, fps} = useVideoConfig(); const names: string[] = [].concat(e.country ?? []); const hot = countries.features.filter((c: any) => names.includes(c.properties.name)); const t = p(f, 0, 46, io);
  const world_ = geoMercator().fitExtent([[0, 0], [W, H]], {type: 'Sphere'} as any); const fit = hot.length ? geoMercator().fitExtent([[W * 0.24, H * 0.2], [W * 0.76, H * 0.8]], {type: 'FeatureCollection', features: hot} as any) : world_.scale(W / 6.4);
  const wide = Math.max(W / 5.4, fit.scale() * 0.3); const sc = hot.length ? Math.exp(mix(t, Math.log(wide), Math.log(fit.scale() * (e.zoom ?? 0.75)))) : W / 6.4; const c = hot.length ? fit.invert!([W / 2, H / 2])! : [10, 25];
  const pr = geoMercator().center(c as any).scale(sc).translate([W * (e.x ?? 50) / 100, H * (e.y ?? 50) / 100]); const path = geoPath(pr); const land = L.dark ? '#2C2C31' : '#5E5F5A';
  return <div style={{position: 'relative', width: W, height: H, background: L.dark ? 'transparent' : '#121314'}}><svg width={W} height={H}>
    {countries.features.map((x: any, i: number) => {const on = hot.includes(x); return !on && <path key={i} d={path(x) ?? ''} fill={land} stroke="#141416" strokeWidth={1.6 * u} />;})}
    {[...hot].map((x: any) => {const k = (e.light ?? []).findIndex((q: any) => q.country === x.properties.name); return {x, k, at: k < 0 ? 16 + hot.indexOf(x) * 5 : itemF(e, e.light[k], k, fps)};}).sort((a, b) => a.at - b.at).map(({x, at}, i) => {const q = p(f, at, 12), hit = p(f, at, 6) - p(f, at + 8, 18); return <g key={i}><path d={path(x) ?? ''} fill={land} stroke="#141416" strokeWidth={1.6 * u} /><path d={path(x) ?? ''} opacity={q} fill={L.accent} stroke="#fff" strokeWidth={(5 + 12 * hit) * u} strokeLinejoin="round" style={{filter: `drop-shadow(0 0 ${(22 + 40 * hit) * u}px ${alpha(L.accent, 0.8)})`}} /></g>;})}
    {(e.routes ?? []).map((r: any, i: number) => {const a = pr(r.from)!, b = pr(r.to)!; const q = p(f, itemF(e, r, i, fps) + 24, 34, io); const m = [(a[0] + b[0]) / 2, Math.min(a[1], b[1]) - Math.abs(a[0] - b[0]) * 0.22]; const X = (1 - q) ** 2 * a[0] + 2 * (1 - q) * q * m[0] + q * q * b[0], Y = (1 - q) ** 2 * a[1] + 2 * (1 - q) * q * m[1] + q * q * b[1];
      return <g key={i}><path d={`M${a} Q${m} ${b}`} pathLength={1} fill="none" stroke="#fff" strokeWidth={4 * u} strokeDasharray="1" strokeDashoffset={1 - q} /><circle cx={X} cy={Y} r={13 * u} fill="#fff" /></g>;})}
    {(e.pins ?? []).map((n: any, i: number) => {const xy = pr(n.lonlat)!; const d = f - itemF(e, n, i, fps) - 20; const s = pop(d, fps); const ring = (Math.max(0, d) % 40) / 40; return s > 0 && <g key={i} transform={`translate(${xy[0]} ${xy[1]})`}><circle r={mix(ring, 10, 70) * u} fill="none" stroke="#fff" strokeWidth={3 * u} opacity={1 - ring} /><circle r={16 * u * s} fill="#fff" />{n.label && <text y={-34 * u} textAnchor="middle" fill="#fff" fontFamily="Inter" fontWeight={800} fontSize={42 * u * s} style={{paintOrder: 'stroke', stroke: 'rgba(0,0,0,.6)', strokeWidth: 8 * u}}>{n.label}</text>}</g>;})}</svg></div>;
};
export const Progress = ({e, L, u, f}: P) => {const {fps} = useVideoConfig(); const W = (e.w ?? 900) * u; const t = p(f, 4, (e.dur ?? 1.4) * fps, io) * (e.to ?? 100); return <div style={{width: W, fontFamily: 'Inter', fontWeight: 800, color: L.ink}}><div style={{display: 'flex', justifyContent: 'space-between', fontSize: 44 * u, marginBottom: 18 * u}}><span>{e.label}</span><span style={{fontVariantNumeric: 'tabular-nums', color: L.accent}}>{Math.round(t)}%</span></div>
  <div style={{height: 40 * u, borderRadius: 40, background: alpha(L.ink, 0.13), overflow: 'hidden'}}><div style={{height: '100%', width: `${t}%`, borderRadius: 40, background: `linear-gradient(90deg, ${alpha(L.accent, 0.55)}, ${L.accent})`, boxShadow: `0 0 ${30 * u}px ${L.accent}`}} /></div></div>;};
