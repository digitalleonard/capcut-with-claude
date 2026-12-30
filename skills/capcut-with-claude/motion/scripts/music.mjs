// Original background music, written by this script (nothing sampled, nothing to license).
//   node music.mjs out.wav <seconds> [mood: upbeat|calm|tense] [marks "0,69.8,148.7"] [seed]
// Each mark is a new chapter: the band drops out just before it, then a fresh arrangement starts on it.
import fs from 'fs';
const [out, durA, mood = 'upbeat', marksA = '', seedA = '7'] = process.argv.slice(2), SR = 44100, dur = +durA, N = Math.ceil(dur * SR);
const M = {upbeat: {bpm: 104, root: 45, prog: [[[0, 3, 7, 10], [-4, 0, 3, 7], [3, 7, 10, 14], [-2, 2, 5, 9]], [[-4, 0, 3, 7], [-2, 2, 5, 10], [0, 3, 7, 10], [0, 3, 7, 14]], [[5, 8, 12, 15], [0, 3, 7, 10], [-4, 0, 3, 10], [-2, 2, 5, 9]]]},
  calm: {bpm: 84, root: 48, prog: [[[0, 4, 7, 11], [-3, 0, 4, 7], [5, 9, 12, 16], [-5, -1, 2, 7]], [[5, 9, 12, 16], [0, 4, 7, 11], [-3, 0, 4, 7], [-5, -1, 2, 5]]]},
  tense: {bpm: 92, root: 40, prog: [[[0, 3, 7, 12], [-4, 0, 3, 8], [1, 5, 8, 12], [-2, 2, 5, 10]]]}}[mood];
let sd = +seedA; const rnd = () => ((sd = (sd * 16807) % 2147483647) / 2147483647);
const L = new Float32Array(N), R = new Float32Array(N), DL = new Float32Array(N), DR = new Float32Array(N), beat = 60 / M.bpm, hz = (m) => 440 * 2 ** ((m - 69) / 12);
const cache = {}, one = (k, sec, f) => (cache[k] ??= (() => {const n = Math.round(sec * SR), a = new Float32Array(n); f(a, n); return a;})());
const put = (a, t, g, pan = 0, dry = 1) => {const o = Math.round(t * SR), l = g * Math.min(1, 1 - pan), r = g * Math.min(1, 1 + pan), X = dry ? DL : L, Y = dry ? DR : R; for (let i = Math.max(0, -o); i < a.length && o + i < N; i++) {X[o + i] += a[i] * l; Y[o + i] += a[i] * r;}};
// voices: soft pad, mallet pluck, round bass, felt keys, kick, clap, hat, riser
const pad = (m, sec) => one('p' + m + sec.toFixed(2), sec + 0.6, (a, n) => {const f = hz(m), ph = [rnd(), rnd(), rnd()]; let y = 0, z = 0; for (let i = 0; i < n; i++) {const t = i / SR; let s = 0; [0.996, 1, 1.0045].forEach((d, k) => (s += 2 * ((f * d * t + ph[k]) % 1) - 1)); const c = 0.035 + 0.02 * Math.sin(t * 1.3); y += c * (s / 3 - y); z += c * (y - z); a[i] = z * Math.min(1, t / 0.5) * Math.min(1, (n - i) / SR / 0.6);}});
const pluck = (m) => one('k' + m, 1.1, (a, n) => {const f = hz(m); for (let i = 0; i < n; i++) {const t = i / SR, e = Math.exp(-t * 5.5); a[i] = (Math.sin(6.2832 * f * t + 1.6 * Math.exp(-t * 16) * Math.sin(6.2832 * f * 4 * t)) * e + 0.25 * Math.sin(6.2832 * f * 2 * t) * Math.exp(-t * 9)) * Math.min(1, t / 0.003);}});
const keys = (m) => one('e' + m, 2.2, (a, n) => {const f = hz(m); for (let i = 0; i < n; i++) {const t = i / SR; a[i] = Math.sin(6.2832 * f * t + 0.7 * Math.exp(-t * 4) * Math.sin(6.2832 * f * 2 * t)) * Math.exp(-t * 2.1) * Math.min(1, t / 0.006) * Math.min(1, (n - i) / 2000);}});
const bass = (m, sec) => one('b' + m + sec.toFixed(2), sec, (a, n) => {const f = hz(m); for (let i = 0; i < n; i++) {const t = i / SR; a[i] = Math.tanh(1.5 * (Math.sin(6.2832 * f * t) + 0.28 * Math.sin(12.566 * f * t))) * Math.min(1, t / 0.008) * Math.min(1, (n - i) / 1800) * Math.exp(-t * 0.9);}});
const kick = one('kick', 0.32, (a, n) => {let ph = 0; for (let i = 0; i < n; i++) {const t = i / SR; ph += (46 + 95 * Math.exp(-t * 38)) / SR; a[i] = Math.sin(6.2832 * ph) * Math.exp(-t * 11) * Math.min(1, i / 40);}});
const clap = one('clap', 0.22, (a, n) => {let y = 0; for (let i = 0; i < n; i++) {const t = i / SR, w = rnd() * 2 - 1; y += 0.32 * (w - y); a[i] = (w - y) * 0.7 * (Math.exp(-t * 28) + 0.6 * Math.exp(-Math.abs(t - 0.013) * 380));}});
const hat = one('hat', 0.07, (a, n) => {let y = 0; for (let i = 0; i < n; i++) {const w = rnd() * 2 - 1; y += 0.6 * (w - y); a[i] = (w - y) * Math.exp(-i / SR * 75);}});
const riser = one('riser', 1.6, (a, n) => {let y = 0; for (let i = 0; i < n; i++) {const q = i / n, w = rnd() * 2 - 1; y += (0.02 + 0.3 * q * q) * (w - y); a[i] = y * q * q * Math.min(1, (n - i) / 900);}});
const marks = [...new Set([0, ...marksA.split(',').filter(Boolean).map(Number)])].sort((a, b) => a - b).filter((x) => x < dur - 4), duck = [];
marks.forEach((s0, c) => {
  const s1 = marks[c + 1] ?? dur, bar = beat * 4, bars = Math.ceil((s1 - s0) / bar), prog = M.prog[c % M.prog.length], hook = c === 0, pat = [[0, 1.5, 2.5, 3], [0, 0.75, 1.5, 2.5, 3.25], [0.5, 1.5, 2, 3.5]][c % 3], flavour = c % 3;
  for (let b = 0; b < bars; b++) {
    const t = s0 + b * bar, left = s1 - t, ch = prog[b % 4], lvl = Math.min(3, (hook ? 1 : 0) + (b >= 2 ? 1 : 0) + (b >= 4 ? 1 : 0) + (b >= 8 ? 1 : 0)), rest = b % 16 === 14 || b % 16 === 15, last = left < bar * 1.05 && c < marks.length - 1;
    const G = Math.min(1, (left + 0.05) / bar), sec = Math.min(bar, Math.max(0.3, left)); ch.slice(0, 4).forEach((n, k) => put(pad(M.root + 12 + n, +sec.toFixed(2)), t, 0.15 * G, (k - 1.5) * 0.25, 0));
    const on = (x) => t + x * beat < s1 - (last ? beat * 1.2 : 0.05);
    if (lvl >= 1) pat.forEach((x) => on(x) && put(bass(M.root - 12 + ch[0] + (ch[0] < -2 ? 12 : 0), beat * 0.7), t + x * beat, 0.3));
    for (let i = 0; i < 8; i++) {const n = ch[[0, 2, 1, 3, 2, 1, 3, 2][(i + b * (flavour + 1)) % 8]] + (i % 4 === 3 ? 24 : 12); if (on(i / 2) && (flavour !== 1 || i % 2 === 0 || rnd() > 0.45)) put(flavour === 2 ? keys(M.root + n) : pluck(M.root + 12 + n), t + i * beat / 2 + (rnd() - 0.5) * 0.006, (flavour === 2 ? 0.13 : 0.12) * (0.7 + 0.5 * rnd()), Math.sin(i * 1.9 + b) * 0.45);}
    if (lvl >= 2 && !rest) {for (const x of flavour === 1 ? [0, 1.75, 2.5] : [0, 1, 2, 3]) if (on(x)) {put(kick, t + x * beat, 0.42); duck.push(t + x * beat);}
      for (const x of [1, 3]) on(x) && put(clap, t + x * beat, 0.15, 0.06);}
    if (lvl >= 3 && !rest) for (let i = 0; i < 8; i++) on(i / 2) && put(hat, t + (i / 2 + (i % 2 ? 0.04 : 0)) * beat, i % 2 ? 0.12 : 0.06, 0.25);
    if (b % 16 === 15 || last) put(riser, Math.max(0, (last ? s1 : t + bar) - 1.6), 0.5);
  }
});
// kick pumps the pads; then a small stereo echo + room; gentle clip; fades
const env = new Float32Array(N).fill(1); for (const t of duck) {const o = Math.round(t * SR), n = Math.round(beat * 0.8 * SR); for (let i = 0; i < n && o + i < N; i++) env[o + i] = Math.min(env[o + i], 0.45 + 0.55 * (i / n) ** 0.7);}
const e1 = Math.round(beat * 0.75 * SR), combs = [1557, 1617, 1491, 1422].map((x) => ({b: new Float32Array(x), i: 0, l: 0})), bufs = [new Float32Array(e1), new Float32Array(e1)]; let q = 0;
for (let i = 0; i < N; i++) {
  let l = L[i] * env[i] + DL[i], r = R[i] * env[i] + DR[i]; const m = L[i] * 0.5 + DL[i] * 0.22 + R[i] * 0.2; let rev = 0; for (const c of combs) {const y = c.b[c.i]; c.l += 0.45 * (y - c.l); c.b[c.i] = m + c.l * 0.8; c.i = (c.i + 1) % c.b.length; rev += y;}
  const el = bufs[0][q], er = bufs[1][q]; bufs[0][q] = l * 0.2 + er * 0.35; bufs[1][q] = r * 0.2 + el * 0.35; q = (q + 1) % e1; const f = Math.min(1, i / SR / 0.15, (N - i) / SR / 3);
  L[i] = Math.tanh((l + el * 0.6 + rev * 0.1) * 1.1) * f; R[i] = Math.tanh((r + er * 0.6 - rev * 0.07) * 1.1) * f;
}
const B = Buffer.alloc(44 + N * 4); B.write('RIFF', 0); B.writeUInt32LE(36 + N * 4, 4); B.write('WAVEfmt ', 8); B.writeUInt32LE(16, 16); B.writeUInt16LE(1, 20); B.writeUInt16LE(2, 22); B.writeUInt32LE(SR, 24); B.writeUInt32LE(SR * 4, 28); B.writeUInt16LE(4, 32); B.writeUInt16LE(16, 34); B.write('data', 36); B.writeUInt32LE(N * 4, 40);
for (let i = 0; i < N; i++) {B.writeInt16LE(Math.round(Math.max(-1, Math.min(1, L[i])) * 32000), 44 + i * 4); B.writeInt16LE(Math.round(Math.max(-1, Math.min(1, R[i])) * 32000), 46 + i * 4);} fs.writeFileSync(out, B);
