import {AbsoluteFill, Img, staticFile} from 'remotion';
import {alpha} from './theme';

/** Thumbnails, 1280x720. text: "BIG *WORD*" with new lines; layouts full, side, versus, zoom */
const Words = ({t, size, align = 'left'}: any) => <div style={{fontFamily: 'Anton', fontSize: size, lineHeight: 1.06, textTransform: 'uppercase', color: t.color ?? '#fff', textAlign: align}}>
  {String(t.text ?? '').split('\n').map((l, i) => <div key={i} style={{whiteSpace: 'pre'}}>{l.split(/(\*[^*]+\*)/).filter(Boolean).map((s, j) => {const on = s.startsWith('*'); return <span key={j} style={{color: on ? t.accent ?? '#FFE100' : undefined, WebkitTextStroke: `${size * 0.13}px ${t.stroke ?? '#0B0B0D'}`, paintOrder: 'stroke fill', filter: `drop-shadow(0 ${size * 0.05}px ${size * 0.06}px rgba(0,0,0,.45))`} as any}>{on ? s.slice(1, -1) : s}</span>;})}</div>)}</div>;
/** Biggest size at which the longest line fits. Anton capitals are about 0.47 of their size wide */
const fit = (t: any, w: number, h: number) => {const L = String(t.text ?? '').replace(/\*/g, '').split('\n'); return Math.min(t.size ?? 260, w / Math.max(1, ...L.map((l) => l.length * 0.47 + 0.25)), h / (L.length * 1.12));};
const Pic = ({s, z = 1, x = 50, y = 50}: any) => <Img src={staticFile(s)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: `${x}% ${y}%`, transform: `scale(${z})`, transformOrigin: `${x}% ${y}%`}} />;
export const Thumb = ({thumb: t}: any) => {
  const bg = t.bg ?? '#FFC400', v = t.layout ?? 'full', f = t.focus ?? [50, 50], z = t.zoom ?? 1;
  if (v === 'side') return <AbsoluteFill style={{background: `radial-gradient(circle at 25% 40%, ${alpha('#fff', 0.35)}, transparent 60%), ${bg}`}}>{t.picture && <div style={{position: 'absolute', [t.flip ? 'left' : 'right']: 0, top: 0, bottom: 0, width: 700, overflow: 'hidden', clipPath: t.flip ? 'polygon(0 0,100% 0,86% 100%,0 100%)' : 'polygon(14% 0,100% 0,100% 100%,0 100%)'}}><Pic s={t.picture} z={z} x={f[0]} y={f[1]} /></div>}
    <div style={{position: 'absolute', [t.flip ? 'right' : 'left']: 48, top: 0, bottom: 0, width: 560, display: 'flex', alignItems: 'center'}}><Words t={t} size={fit(t, 560, 600)} /></div></AbsoluteFill>;
  if (v === 'versus') return <AbsoluteFill style={{background: '#000'}}>{['picture', 'picture2'].map((k, i) => <div key={k} style={{position: 'absolute', inset: 0, clipPath: i ? 'polygon(53% 0,100% 0,100% 100%,47% 100%)' : 'polygon(0 0,52% 0,46% 100%,0 100%)'}}><div style={{position: 'absolute', [i ? 'right' : 'left']: 0, top: 0, bottom: 0, width: '54%'}}><Pic s={t[k]} z={z} /></div></div>)}
    <div style={{position: 'absolute', left: 0, right: 0, bottom: 26, display: 'flex', justifyContent: 'center'}}><Words t={t} size={fit(t, 1190, 250)} align="center" /></div></AbsoluteFill>;
  const zoom = v === 'zoom'; const top = t.at === 'top';
  return <AbsoluteFill style={{background: '#000'}}>{t.picture && <Pic s={t.picture} z={t.zoom ?? (zoom ? 1.7 : 1)} x={f[0]} y={f[1]} />}<AbsoluteFill style={{background: `linear-gradient(${top ? 0 : 180}deg, transparent 45%, rgba(0,0,0,.72))`}} />{zoom && <AbsoluteFill style={{boxShadow: `inset 0 0 0 18px ${bg}`}} />}
    <div style={{position: 'absolute', left: 50, right: 50, [top ? 'top' : 'bottom']: zoom ? 44 : 30}}><Words t={t} size={fit(t, 1170, 330)} /></div></AbsoluteFill>;
};
