import {CSSProperties} from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {alpha, Look, mix, out5, p, pop} from './theme';
import type {El} from './types';

export type P = {e: El; L: Look; u: number; f: number}; // f = frames since the element appeared
const SIZE: Record<string, number> = {small: 72, body: 50, key: 148, huge: 230, note: 66};

/** Voice-synced type. e.lines = [[{t, s, at}]]; `at` is seconds relative to the scene and is filled in by editor.py */
export const Headline = ({e, L, u}: P) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig();
  const k = e.size ?? 1; const align = e.align ?? 'center'; const mode = e.motion ?? 'rise';
  return <div style={{display: 'flex', flexDirection: 'column', alignItems: align === 'left' ? 'flex-start' : align === 'right' ? 'flex-end' : 'center'}}>
    {e.lines.map((line: any[], li: number) => {
      const hasKey = line.some((w) => w.s === 'key' || w.s === 'huge');
      return <div key={li} style={{display: 'flex', flexWrap: 'nowrap', alignItems: 'baseline', whiteSpace: 'nowrap', lineHeight: hasKey ? 1.02 : 1.14, gap: `0 ${(hasKey ? 24 : 15) * u * k}px`}}>
        {line.map((w, wi) => {
          const s = w.s ?? 'small'; const fs = (SIZE[s] ?? 72) * u * k; const d = f - w.at * fps;
          const key = s === 'key' || s === 'huge'; const ft = key ? L.key : s === 'note' ? L.note : L.small;
          const color = w.c === 'accent' ? L.accent : w.c === 'soft' ? L.soft : w.c === 'ink' ? L.ink : key ? L.accent : L.ink;
          const st: CSSProperties = {...ft, fontSize: fs, color, display: 'inline-block', paddingRight: ft.fontStyle ? '0.06em' : 0,
            textShadow: L.shade ? `0 ${3 * u}px ${10 * u}px rgba(0,0,0,.75), 0 0 ${44 * u}px rgba(0,0,0,.6)` : L.glow && key ? `0 0 ${26 * u}px ${alpha(L.accent, 0.75)}` : L.glow ? `0 0 ${16 * u}px ${alpha(L.ink, 0.35)}` : undefined};
          if (mode === 'letters' && key) return <span key={wi} style={{...st, whiteSpace: 'pre'}}>{[...w.t].map((c, i) => {
            const t = p(d, i * 1.1, 11); return <span key={i} style={{display: 'inline-block', opacity: t, filter: `blur(${(1 - t) * 14 * u}px)`, transform: `translateY(${(1 - t) * 0.32}em)`}}>{c}</span>;})}</span>;
          if (mode === 'mask') return <span key={wi} style={{overflow: 'hidden', display: 'inline-block', padding: '0.08em 0.03em 0.16em'}}><span style={{...st, transform: `translateY(${(1 - p(d, 0, 13)) * 125}%)`}}>{w.t}</span></span>;
          const t = p(d, 0, key ? 13 : 9);
          return <span key={wi} style={{...st, opacity: Math.min(1, t * 1.3), filter: t < 1 ? `blur(${(1 - t) * (key ? 16 : 7) * u}px)` : undefined,
            transform: `translateY(${(1 - t) * 0.42}em) scale(${key ? mix(t, 1.16, 1) : 1})`}}>{w.t}</span>;
        })}
      </div>;
    })}
    {e.underline && <svg width={420 * u * k} height={36 * u} viewBox="0 0 420 36" style={{marginTop: 4 * u, overflow: 'visible'}}>
      <path d="M4 22 C 120 4, 300 2, 416 14 C 300 14, 190 20, 120 30" fill="none" stroke={L.accent} strokeWidth={6} strokeLinecap="round" pathLength={1} strokeDasharray="1" strokeDashoffset={1 - p(f, (e.underlineAt ?? e.at + 0.5) * fps, 16)} /></svg>}
  </div>;
};

/** Oversized faded words that sit behind everything */
export const Ghost = ({e, L, u, f}: P) => <div style={{...L.key, fontSize: (e.size ?? 1) * 430 * u, lineHeight: 0.86, color: alpha(L.ink, L.dark ? 0.09 : 0.085), whiteSpace: 'pre',
  transform: `translateX(${mix(p(f, 0, 160, out5), 90, -50) * u}px)`, opacity: p(f, 0, 18)}}>{e.text}</div>;

export const Chip = ({e, L, u, f}: P) => {
  const {fps} = useVideoConfig(); const v = e.variant ?? 'pill'; const fs = (e.size ?? 1) * 58 * u;
  const wipe = p(f, 0, 14); const s = pop(f, fps);
  if (v === 'select') return <div style={{position: 'relative', padding: `${10 * u}px ${30 * u}px`, transform: `scale(${s})`, border: `${3 * u}px dashed ${L.ink}`, ...L.small, fontSize: fs, color: L.ink, whiteSpace: 'nowrap'}}>{e.text}
    {[[0, 0], [1, 0], [0, 1], [1, 1]].map(([a, b], i) => <i key={i} style={{position: 'absolute', width: 15 * u, height: 15 * u, background: L.ink, left: a ? undefined : -9 * u, right: a ? -9 * u : undefined, top: b ? undefined : -9 * u, bottom: b ? -9 * u : undefined}} />)}</div>;
  const bg = v === 'tape' ? '#FFE100' : v === 'outline' ? 'transparent' : v === 'dark' ? L.ink : L.accent;
  const ink = v === 'tape' ? '#111' : v === 'outline' ? L.ink : v === 'dark' ? L.bg : L.accent === '#FFFFFF' ? '#17171A' : L.dark && L.accent !== '#FF2323' ? '#0b0b0c' : '#fff';
  return <div style={{fontFamily: 'Inter', fontWeight: 800, letterSpacing: '-0.03em', fontSize: fs, whiteSpace: 'nowrap', color: ink, background: bg,
    border: v === 'outline' ? `${3 * u}px solid ${L.ink}` : undefined, borderRadius: (v === 'pill' ? 26 : v === 'tape' ? 8 : 14) * u, padding: `${14 * u}px ${36 * u}px`,
    clipPath: v === 'pill' || v === 'outline' ? undefined : `inset(0 ${(1 - wipe) * 100}% 0 0)`, transform: v === 'pill' || v === 'outline' ? `scale(${s})` : `rotate(${v === 'tape' ? -6 : 0}deg)`,
    boxShadow: L.glow ? `0 0 ${50 * u}px ${alpha(L.accent, 0.4)}` : `0 ${16 * u}px ${36 * u}px rgba(0,0,0,.18)`}}>{e.text}</div>;
};

export const Counter = ({e, L, u, f}: P) => {
  const {fps} = useVideoConfig(); const dur = (e.dur ?? 1.1) * fps; const t = p(f, 0, dur);
  const n = mix(t, e.from ?? 0, e.to); const land = pop(f, fps, dur * 0.72);
  const txt = n.toLocaleString('en-US', {minimumFractionDigits: e.decimals ?? 0, maximumFractionDigits: e.decimals ?? 0});
  return <div style={{textAlign: 'center', transform: `scale(${1 + 0.07 * Math.sin(land * Math.PI)})`}}>
    <div style={{fontFamily: 'Inter', fontWeight: 800, letterSpacing: '-0.05em', fontVariantNumeric: 'tabular-nums', fontSize: (e.size ?? 1) * 190 * u, lineHeight: 1, color: e.color ?? L.accent,
      textShadow: L.shade ? `0 ${4 * u}px ${16 * u}px rgba(0,0,0,.7)` : L.dark ? `0 0 ${60 * u}px ${alpha(e.color ?? L.accent, 0.7)}` : `0 0 ${70 * u}px ${alpha(e.color ?? L.accent, 0.35)}`, whiteSpace: 'nowrap'}}>{e.prefix ?? ''}{txt}{e.suffix ?? ''}</div>
    {e.label && <div style={{...L.small, color: L.ink, fontSize: 56 * u, marginTop: 14 * u, opacity: p(f, dur * 0.5, 12), whiteSpace: 'nowrap'}}>{e.label}</div>}
  </div>;
};
