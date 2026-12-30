import {Img, OffthreadVideo, staticFile, useVideoConfig} from 'remotion';
import {alpha, io, mix, p} from './theme';
import type {P} from './Text';

/** Walk through a real page or app screen: the view glides to each stop and the cursor clicks there.
    Stops are in percent of the picture, so a tall page scrolls by itself. */
export const Walk = ({e, L, u, f}: P) => {
  const {fps} = useVideoConfig(); const lap = e.device === 'laptop'; const W = (e.w ?? 1240) * u, H = (e.h ?? 720) * u, bar = (e.device === 'window' ? 54 : 70) * u, VH = H - bar;
  const ratio = e.ratio ?? 0.6; const stops: any[] = [{at: e.at, x: 50, y: 0, s: 1}, ...(e.stops ?? [])];
  const pos = (k: any): [number, number, number] => {const s = k.s ?? 1.45, w = W * s, h = w * ratio; return [s, Math.min(0, Math.max(W - w, W / 2 - (k.x / 100) * w)), Math.min(0, Math.max(VH - h, VH / 2 - (k.y / 100) * h))];};
  let i = 0; while (i + 1 < stops.length && f >= (stops[i + 1].at - e.at) * fps - 14) i++;
  const t = i ? p(f, (stops[i].at - e.at) * fps - 14, 24, io) : 1; const a = pos(stops[Math.max(0, i - 1)]), b = pos(stops[i]); const [s, x, y] = a.map((v, k) => mix(t, v, b[k]));
  const tip = (k: any, q: [number, number, number]) => [q[1] + ((k.px ?? k.x) / 100) * W * q[0], q[2] + ((k.py ?? k.y) / 100) * W * q[0] * ratio]; const c0 = i > 1 ? tip(stops[i - 1], [s, x, y]) : [W * 0.72, VH * 1.04], c1 = i ? tip(stops[i], [s, x, y]) : c0; const cx = mix(t, c0[0], c1[0]), cy = mix(t, c0[1], c1[1]);
  const hit = i && stops[i].click !== false ? f - (stops[i].at - e.at) * fps - 10 : -1; const press = hit >= 0 && hit < 8 ? 0.84 : 1; const A = L.accent === '#FFFFFF' ? '#3D8BFF' : L.accent; const box = i && stops[i].w ? stops[i] : null;
  const pic: any = {position: 'absolute', left: 0, top: 0, width: W * s, height: W * s * ratio, transform: `translate(${x}px,${y}px)`, maxWidth: 'none'}; const file = /^https?:/.test(e.src) ? e.src : staticFile(e.src);
  const body = <div style={{width: W, height: H, borderRadius: (lap ? 16 : 24) * u, overflow: 'hidden', background: '#fff', position: 'relative', boxShadow: lap ? undefined : `0 ${46 * u}px ${110 * u}px rgba(0,0,0,${L.dark ? 0.66 : 0.26})`}}>
    <div style={{height: bar, background: '#E9EAEE', display: 'flex', alignItems: 'center', gap: 11 * u, padding: `0 ${24 * u}px`}}>{['#FF5F57', '#FEBC2E', '#28C840'].map((c) => <i key={c} style={{width: 17 * u, height: 17 * u, borderRadius: 99, background: c}} />)}
      <div style={{flex: 1, textAlign: e.device === 'window' ? 'center' : 'left', marginLeft: 18 * u, height: 44 * u, lineHeight: `${44 * u}px`, borderRadius: 22 * u, padding: `0 ${24 * u}px`, background: e.device === 'window' ? 'transparent' : '#fff', fontFamily: 'Inter', fontWeight: 400, fontSize: 25 * u, color: '#33353c', whiteSpace: 'nowrap', overflow: 'hidden'}}>{e.url ?? e.title ?? ''}</div></div>
    <div style={{position: 'relative', height: VH, overflow: 'hidden'}}>{/\.(mp4|webm|mov)$/i.test(e.src) ? <OffthreadVideo muted src={file} style={pic} /> : <Img src={file} style={pic} />}
      {box && <div style={{position: 'absolute', left: x + ((box.x - box.w / 2) / 100) * W * s, top: y + ((box.y - (box.h ?? 6) / 2) / 100) * W * s * ratio, width: (box.w / 100) * W * s, height: ((box.h ?? 6) / 100) * W * s * ratio, border: `${6 * u}px solid ${A}`, borderRadius: 14 * u, background: alpha(A, 0.1), opacity: p(f, (box.at - e.at) * fps, 10)}} />}
      {hit >= 0 && hit < 18 && <div style={{position: 'absolute', left: cx, top: cy, width: 100 * u, height: 100 * u, borderRadius: 99, border: `${6 * u}px solid ${A}`, transform: `translate(-50%,-50%) scale(${p(hit, 0, 16)})`, opacity: 1 - p(hit, 2, 16)}} />}
      <svg width={52 * u} height={62 * u} viewBox="0 0 26 31" style={{position: 'absolute', left: cx, top: cy, transform: `scale(${press})`, transformOrigin: '0 0', filter: 'drop-shadow(0 3px 5px rgba(0,0,0,.4))'}}><path d="M1 1 L1 24 L7 18.5 L11 28.5 L15.5 26.5 L11.5 17 L20 17 Z" fill="#111" stroke="#fff" strokeWidth={2} /></svg></div>
    {e.label && <div style={{position: 'absolute', right: 16 * u, bottom: 14 * u, fontFamily: 'Inter', fontWeight: 800, fontSize: 21 * u, color: '#fff', background: 'rgba(12,12,16,.78)', borderRadius: 9 * u, padding: `${7 * u}px ${14 * u}px`}}>{e.label}</div>}</div>;
  if (!lap) return body;
  return <div style={{filter: `drop-shadow(0 ${40 * u}px ${60 * u}px rgba(0,0,0,.34))`}}><div style={{padding: 16 * u, background: '#17181C', borderRadius: 28 * u}}>{body}</div>
    <div style={{height: 30 * u, margin: `0 ${-70 * u}px`, background: 'linear-gradient(#D9DBE0,#8E929B)', borderRadius: `${5 * u}px ${5 * u}px ${26 * u}px ${26 * u}px`, position: 'relative'}}><div style={{position: 'absolute', left: '50%', width: 190 * u, height: 12 * u, marginLeft: -95 * u, background: '#9A9EA7', borderRadius: `0 0 ${10 * u}px ${10 * u}px`}} /></div></div>;
};
