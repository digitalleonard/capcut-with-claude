import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import {useLayoutEffect, useMemo} from 'react';
import {useVideoConfig} from 'remotion';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import {alpha, Look, mix, p, pop} from './theme';
import type {P} from './Text';

const Env = () => {
  const {gl, scene} = useThree();
  useLayoutEffect(() => {
    const g = new THREE.PMREMGenerator(gl); const rt = g.fromScene(new RoomEnvironment(), 0.03);
    scene.environment = rt.texture; return () => {rt.dispose(); g.dispose();};
  }, [gl, scene]);
  return null;
};
const FIN: Record<string, any> = {
  gold: {color: '#E0A33E', metalness: 1, roughness: 0.24}, silver: {color: '#D5D9DF', metalness: 1, roughness: 0.2},
  dark: {color: '#2A2A2F', metalness: 0.7, roughness: 0.3}, clay: {color: '#F3EEE2', metalness: 0, roughness: 0.75},
};
const M = ({k, L, ...o}: any) => <meshPhysicalMaterial {...(k === 'accent' ? {color: L.accent === '#FFFFFF' ? '#EDEDED' : L.accent, metalness: 0.15, roughness: 0.32, clearcoat: 0.8} : FIN[k] ?? FIN.silver)} {...o} />;
const Glass = (o: any) => <meshPhysicalMaterial color="#dff1ff" metalness={0} roughness={0.04} transparent opacity={0.26} side={THREE.DoubleSide} depthWrite={false} {...o} />;
const Box = ({s, r = 0.08, children, ...o}: any) => {
  const g = useMemo(() => new RoundedBoxGeometry(s[0], s[1], s[2], 5, r), [s[0], s[1], s[2], r]);
  return <mesh geometry={g} {...o}>{children}</mesh>;
};
const canvasTex = (draw: (c: CanvasRenderingContext2D) => void, color = true) => {
  const el = document.createElement('canvas'); el.width = el.height = 512; const c = el.getContext('2d')!; draw(c);
  const t = new THREE.CanvasTexture(el); if (color) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
};
const lathe = (pts: number[][]) => pts.map(([x, y]) => new THREE.Vector2(x, y));
type O = {t: number; f: number; L: Look; k: string; e: any}; // t = 0..1 action progress

const Coin = ({L, k, e}: O) => {
  const sym = e.symbol ?? '$';
  const tex = useMemo(() => canvasTex((c) => {c.fillStyle = '#6d6d6d'; c.fillRect(0, 0, 512, 512); c.fillStyle = '#fff'; c.font = '800 330px Inter, Arial'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(sym, 256, 276);
    c.strokeStyle = '#fff'; c.lineWidth = 12; c.beginPath(); c.arc(256, 256, 222, 0, 7); c.stroke();}), [sym]);
  return <group>
    <mesh rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[1.25, 1.25, 0.22, 96]} /><M k={k} L={L} /></mesh>
    <mesh position={[0, 0, 0.1]}><torusGeometry args={[1.22, 0.075, 20, 96]} /><M k={k} L={L} /></mesh>
    <mesh position={[0, 0, -0.1]}><torusGeometry args={[1.22, 0.075, 20, 96]} /><M k={k} L={L} /></mesh>
    {[1, -1].map((s) => <mesh key={s} position={[0, 0, 0.115 * s]} rotation={[0, s < 0 ? Math.PI : 0, 0]}><circleGeometry args={[1.16, 64]} /><M k={k} L={L} map={tex} bumpMap={tex} bumpScale={6} /></mesh>)}
  </group>;
};
const Key = ({L, k}: O) => <group rotation={[0, 0, -0.75]}>
  <mesh position={[0, 1.05, 0]}><torusGeometry args={[0.46, 0.13, 24, 64]} /><M k={k} L={L} /></mesh>
  {[0, 1, 2].map((i) => <mesh key={i} position={[Math.sin(i * 2.09) * 0.52, 1.05 + Math.cos(i * 2.09) * 0.52, 0]}><torusGeometry args={[0.2, 0.075, 16, 40]} /><M k={k} L={L} /></mesh>)}
  <mesh position={[0, -0.35, 0]}><cylinderGeometry args={[0.115, 0.115, 2.1, 32]} /><M k={k} L={L} /></mesh>
  {[0.45, 0.33].map((y) => <mesh key={y} position={[0, y, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[0.15, 0.05, 12, 40]} /><M k={k} L={L} /></mesh>)}
  {[[-1.22, 0.5], [-0.98, 0.34], [-0.76, 0.44]].map(([y, w]) => <Box key={y} s={[w, 0.16, 0.14]} r={0.03} position={[w / 2 + 0.05, y, 0]}><M k={k} L={L} /></Box>)}
</group>;
const Lock = ({L, k, t, e}: O) => {
  const o = e.open ? t : 0; const curve = useMemo(() => {const pts: THREE.Vector3[] = []; pts.push(new THREE.Vector3(-0.5, -0.4, 0)); for (let i = 0; i <= 16; i++) {const a = Math.PI - (i / 16) * Math.PI; pts.push(new THREE.Vector3(Math.cos(a) * 0.5, 0.35 + Math.sin(a) * 0.5, 0));} pts.push(new THREE.Vector3(0.5, -0.1, 0)); return new THREE.CatmullRomCurve3(pts);}, []);
  return <group position={[0, -0.25, 0]}>
    <group position={[-0.5, 0.95 + o * 0.3, 0]} rotation={[0, o * -0.9, 0]}><mesh position={[0.5, 0, 0]}><tubeGeometry args={[curve, 60, 0.13, 20]} /><M k="silver" L={L} /></mesh></group>
    <Box s={[1.75, 1.45, 0.62]} r={0.16}><M k={k} L={L} /></Box>
    <mesh position={[0, 0.08, 0.32]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.17, 0.17, 0.05, 32]} /><meshStandardMaterial color="#111" /></mesh>
    <Box s={[0.13, 0.38, 0.05]} r={0.02} position={[0, -0.18, 0.32]}><meshStandardMaterial color="#111" /></Box></group>;
};
const Hourglass = ({L, k, f}: O) => {
  const glass = useMemo(() => lathe([[0.72, -1.15], [0.78, -0.85], [0.66, -0.45], [0.2, -0.1], [0.07, 0], [0.2, 0.1], [0.66, 0.45], [0.78, 0.85], [0.72, 1.15]]), []);
  const q = Math.min(0.9, 0.15 + f / 260);
  return <group>
    <mesh renderOrder={2}><latheGeometry args={[new THREE.SplineCurve(glass).getPoints(40), 64]} /><Glass /></mesh>
    <mesh position={[0, 0.12 + 0.4 * (1 - q), 0]} rotation={[Math.PI, 0, 0]}><coneGeometry args={[0.62 * Math.sqrt(1 - q * 0.8), 0.85 * (1 - q) + 0.08, 48]} /><meshStandardMaterial color="#E9B65C" roughness={0.9} /></mesh>
    <mesh position={[0, -1.1 + 0.42 * q, 0]}><coneGeometry args={[0.68, 0.84 * q + 0.05, 48]} /><meshStandardMaterial color="#E9B65C" roughness={0.9} /></mesh>
    <mesh position={[0, -0.45, 0]}><cylinderGeometry args={[0.022, 0.022, 0.95, 8]} /><meshStandardMaterial color="#E9B65C" /></mesh>
    {[1.24, -1.24].map((y) => <group key={y}><mesh position={[0, y, 0]}><cylinderGeometry args={[1.02, 1.02, 0.17, 64]} /><M k={k} L={L} /></mesh><mesh position={[0, y * 0.94, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[0.84, 0.05, 12, 64]} /><M k={k} L={L} /></mesh></group>)}
    {[0.6, 2.7, 4.8].map((a) => <mesh key={a} position={[Math.cos(a) * 0.9, 0, Math.sin(a) * 0.9]}><cylinderGeometry args={[0.06, 0.06, 2.4, 16]} /><M k={k} L={L} /></mesh>)}
  </group>;
};
const Stopwatch = ({L, k, f}: O) => {
  const tex = useMemo(() => canvasTex((c) => {c.fillStyle = '#FBF8F0'; c.fillRect(0, 0, 512, 512); c.translate(256, 256); c.fillStyle = c.strokeStyle = '#1b1b1d'; c.font = '700 46px Inter, Arial'; c.textAlign = 'center'; c.textBaseline = 'middle';
    for (let i = 0; i < 60; i++) {c.save(); c.rotate((i / 60) * Math.PI * 2); c.lineWidth = i % 5 ? 3 : 8; c.beginPath(); c.moveTo(0, -238); c.lineTo(0, i % 5 ? -222 : -206); c.stroke(); c.restore();}
    for (let i = 1; i <= 12; i++) c.fillText(String(i * 5), Math.sin((i / 6) * Math.PI) * 168, -Math.cos((i / 6) * Math.PI) * 168);}), []);
  return <group position={[0, -0.15, 0]}>
    <mesh rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[1.2, 1.2, 0.3, 80]} /><M k={k} L={L} /></mesh>
    <mesh position={[0, 0, 0.16]}><torusGeometry args={[1.17, 0.09, 20, 96]} /><M k={k} L={L} /></mesh>
    <mesh position={[0, 0, 0.155]}><circleGeometry args={[1.1, 64]} /><meshStandardMaterial map={tex} roughness={0.6} /></mesh>
    <group position={[0, 0, 0.2]} rotation={[0, 0, -f / 14]}><Box s={[0.045, 0.98, 0.02]} r={0.008} position={[0, 0.36, 0]}><meshStandardMaterial color="#E0242B" /></Box></group>
    <mesh position={[0, 0, 0.22]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.08, 0.08, 0.05, 24]} /><meshStandardMaterial color="#E0242B" /></mesh>
    <mesh position={[0, 1.36, 0]}><cylinderGeometry args={[0.13, 0.13, 0.3, 24]} /><M k={k} L={L} /></mesh>
    <mesh position={[0, 1.55, 0]}><cylinderGeometry args={[0.22, 0.22, 0.17, 32]} /><M k={k} L={L} /></mesh>
    {[-0.62, 0.62].map((a) => <mesh key={a} position={[Math.sin(a) * 1.35, Math.cos(a) * 1.35, 0]} rotation={[0, 0, -a]}><cylinderGeometry args={[0.1, 0.1, 0.25, 20]} /><M k={k} L={L} /></mesh>)}
  </group>;
};
const Gift = ({L, t, e}: O) => {const o = e.open === false ? 0 : t; const rib = <M k="accent" L={L} />; const box = <meshPhysicalMaterial color={L.dark ? '#1c1c22' : '#fff'} roughness={0.45} clearcoat={0.4} />; return <group position={[0, -0.35, 0]}>
  <Box s={[1.7, 1.25, 1.7]} r={0.05}>{box}</Box><Box s={[0.34, 1.27, 1.73]} r={0.03}>{rib}</Box><Box s={[1.73, 1.27, 0.34]} r={0.03}>{rib}</Box>
  <pointLight position={[0, 0.9, 0]} color={L.accent} intensity={o * 14} distance={4} />
  <group position={[0, 0.78 + o * 0.62, 0]} rotation={[0.1 * o, 0, 0.28 * o]}><Box s={[1.88, 0.34, 1.88]} r={0.05}>{box}</Box><Box s={[0.36, 0.36, 1.9]} r={0.03}>{rib}</Box><Box s={[1.9, 0.36, 0.36]} r={0.03}>{rib}</Box>
    {[-1, 1].map((s) => <mesh key={s} position={[s * 0.33, 0.38, 0]} rotation={[0.2, 0, s * 0.85]} scale={[1, 0.62, 0.7]}><torusGeometry args={[0.29, 0.1, 16, 40]} />{rib}</mesh>)}</group></group>;};
const Bulb = ({L, f}: O) => {
  const prof = useMemo(() => new THREE.SplineCurve(lathe([[0.01, 1.25], [0.55, 1.12], [0.92, 0.6], [0.88, 0.1], [0.55, -0.42], [0.42, -0.75]])).getPoints(50), []);
  const on = 0.75 + 0.25 * Math.sin(f / 9);
  return <group position={[0, -0.05, 0]}>
    <mesh><torusKnotGeometry args={[0.2, 0.026, 90, 8, 2, 5]} /><meshStandardMaterial color="#FFD873" emissive="#FFC24A" emissiveIntensity={3.4 * on} /></mesh>
    <pointLight color="#FFD27A" intensity={7 * on} distance={5} />
    {[-0.14, 0.14].map((x) => <mesh key={x} position={[x, -0.45, 0]}><cylinderGeometry args={[0.018, 0.018, 0.7, 8]} /><meshStandardMaterial color="#999" metalness={1} roughness={0.3} /></mesh>)}
    <mesh renderOrder={2}><latheGeometry args={[prof, 64]} /><Glass opacity={0.3} color="#fff3d6" /></mesh>
    {[0, 1, 2, 3].map((i) => <mesh key={i} position={[0, -0.82 - i * 0.13, 0]} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[0.36, 0.075, 14, 48]} /><M k="silver" L={L} /></mesh>)}
    <mesh position={[0, -1.02, 0]}><cylinderGeometry args={[0.36, 0.33, 0.5, 40]} /><M k="silver" L={L} /></mesh><mesh position={[0, -1.33, 0]}><cylinderGeometry args={[0.24, 0.13, 0.15, 32]} /><meshStandardMaterial color="#1b1b1d" /></mesh></group>;
};
const Magnifier = ({L, k}: O) => <group rotation={[0, 0, 0.7]} position={[0, 0.15, 0]}>
  <mesh position={[0, 0.5, 0]}><torusGeometry args={[0.85, 0.12, 24, 80]} /><M k={k} L={L} /></mesh>
  <mesh position={[0, 0.5, 0]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.8, 0.8, 0.06, 64]} /><Glass opacity={0.3} /></mesh>
  <mesh position={[0, -0.5, 0]}><cylinderGeometry args={[0.1, 0.1, 0.3, 24]} /><M k={k} L={L} /></mesh>
  <mesh position={[0, -1.2, 0]}><capsuleGeometry args={[0.17, 1.0, 12, 32]} /><M k="dark" L={L} /></mesh></group>;
const Trophy = ({L, k}: O) => {
  const pr = useMemo(() => new THREE.SplineCurve(lathe([[0.02, -0.25], [0.35, -0.18], [0.68, 0.25], [0.8, 0.85], [0.84, 1.2], [0.76, 1.2], [0.6, 0.35], [0.02, -0.08]])).getPoints(60), []);
  return <group position={[0, -0.05, 0]}><mesh><latheGeometry args={[pr, 72]} /><M k={k} L={L} side={THREE.DoubleSide} /></mesh>
    {[-1, 1].map((s) => <mesh key={s} position={[s * 0.8, 0.62, 0]} rotation={[0, 0, s > 0 ? -1.5 : 1.64]}><torusGeometry args={[0.38, 0.07, 16, 40, 3.1]} /><M k={k} L={L} /></mesh>)}
    <mesh position={[0, -0.5, 0]}><cylinderGeometry args={[0.1, 0.17, 0.6, 32]} /><M k={k} L={L} /></mesh><mesh position={[0, -0.84, 0]}><cylinderGeometry args={[0.4, 0.48, 0.13, 48]} /><M k={k} L={L} /></mesh><Box s={[1.15, 0.42, 1.15]} position={[0, -1.12, 0]}><meshPhysicalMaterial color="#1c1a1a" roughness={0.3} clearcoat={0.6} /></Box></group>;
};
const Rocket = ({L, f}: O) => {
  const pr = useMemo(() => new THREE.SplineCurve(lathe([[0.01, 1.5], [0.3, 1.05], [0.5, 0.35], [0.5, -0.35], [0.34, -0.85]])).getPoints(50), []); const fin = useMemo(() => {const s = new THREE.Shape(); s.moveTo(0, 0.85); s.quadraticCurveTo(0.5, 0.55, 0.56, -0.22); s.quadraticCurveTo(0.3, 0.06, 0, 0.12); s.closePath(); return new THREE.ExtrudeGeometry(s, {depth: 0.07, bevelEnabled: true, bevelSize: 0.03, bevelThickness: 0.03, bevelSegments: 4});}, []); const fl = 1 + 0.22 * Math.sin(f * 1.7);
  return <group rotation={[0, 0, -0.55]}><mesh><latheGeometry args={[pr, 64]} /><meshPhysicalMaterial color="#F6F6F8" roughness={0.25} clearcoat={0.8} /></mesh>
    <mesh position={[0, 0.42, 0.45]} rotation={[Math.PI / 2 - 0.1, 0, 0]}><cylinderGeometry args={[0.23, 0.23, 0.1, 40]} /><M k="accent" L={L} /></mesh><mesh position={[0, 0.42, 0.49]} rotation={[Math.PI / 2 - 0.1, 0, 0]}><cylinderGeometry args={[0.16, 0.16, 0.08, 40]} /><meshPhysicalMaterial color="#15334f" roughness={0.05} clearcoat={1} /></mesh>
    {[0.5, 2.6, 4.7].map((a) => <group key={a} rotation={[0, a, 0]}><mesh geometry={fin} position={[0.36, -0.95, -0.04]}><M k="accent" L={L} /></mesh></group>)}
    <mesh position={[0, -0.93, 0]}><cylinderGeometry args={[0.28, 0.36, 0.2, 32]} /><M k="dark" L={L} /></mesh>
    <mesh position={[0, -1.03 - 0.42 * fl, 0]} rotation={[Math.PI, 0, 0]}><coneGeometry args={[0.27, 0.95 * fl, 32]} /><meshBasicMaterial color="#FF9A2E" transparent opacity={0.92} /></mesh><mesh position={[0, -1.0 - 0.25 * fl, 0]} rotation={[Math.PI, 0, 0]}><coneGeometry args={[0.15, 0.55 * fl, 32]} /><meshBasicMaterial color="#FFF0B8" /></mesh></group>;
};
const Candles = ({e, f}: O) => {
  const d: number[][] = e.candles ?? (e.trend === 'down' ? [[1.1, 0.7], [0.75, 0.95], [0.95, 0.4], [0.4, 0.05], [0.05, 0.25], [0.25, -0.5], [-0.5, -1]] : [[-1, -0.6], [-0.6, -0.85], [-0.85, -0.2], [-0.2, 0.1], [0.1, -0.12], [-0.12, 0.6], [0.6, 1.15]]);
  return <group>{d.map(([a, b], i) => {const t = p(f, 6 + i * 4, 16); const up = b > a; const c = up ? '#07935A' : '#C4101F'; const h = Math.max(0.06, Math.abs(b - a)) * t; return t > 0 && <group key={i} position={[(i - (d.length - 1) / 2) * 0.46, up ? a + h / 2 : a - h / 2, 0]}>
    <Box s={[0.32, Math.max(0.07, h), 0.32]} r={0.03}><meshPhysicalMaterial color={c} roughness={0.4} clearcoat={0.3} emissive={c} emissiveIntensity={0.1} /></Box><mesh><cylinderGeometry args={[0.025, 0.025, h + 0.42 * t, 8]} /><meshStandardMaterial color={c} /></mesh></group>;})}</group>;
};
const Chipset = ({L, k, e, f}: O) => {
  const s = e.symbol ?? 'AI'; const tex = useMemo(() => canvasTex((c) => {c.clearRect(0, 0, 512, 512); c.fillStyle = '#fff'; c.font = '800 250px Inter, Arial'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(s, 256, 270, 460);}), [s]);
  return <group rotation={[-0.25, 0, 0]}><Box s={[2, 2, 0.26]} r={0.08}><M k="dark" L={L} /></Box><Box s={[1.4, 1.4, 0.2]} r={0.08} position={[0, 0, 0.12]}><meshPhysicalMaterial color="#111116" roughness={0.3} clearcoat={0.7} /></Box>
    <mesh position={[0, 0, 0.235]}><planeGeometry args={[1.3, 1.3]} /><meshStandardMaterial map={tex} transparent color={L.accent} emissive={L.accent} emissiveMap={tex} emissiveIntensity={1 + 0.5 * Math.sin(f / 8)} /></mesh>
    {[0, 1, 2, 3].map((a) => <group key={a} rotation={[0, 0, (a * Math.PI) / 2]}>{[-0.7, -0.35, 0, 0.35, 0.7].map((x) => <Box key={x} s={[0.13, 0.36, 0.07]} r={0.02} position={[x, 1.13, -0.03]}><M k={k === 'dark' ? 'silver' : k} L={L} /></Box>)}</group>)}</group>;
};
const Robot = ({L, f}: O) => {const blink = f % 84 < 5 ? 0.12 : 1; return <group position={[0, -0.1, 0]} rotation={[0, 0, 0.05 * Math.sin(f / 16)]}>
  <Box s={[1.95, 1.5, 1.3]} r={0.38}><meshPhysicalMaterial color="#F4F5F8" roughness={0.25} clearcoat={0.9} /></Box><Box s={[1.55, 0.95, 0.2]} r={0.09} position={[0, 0, 0.6]}><meshPhysicalMaterial color="#0d0e14" roughness={0.1} clearcoat={1} /></Box>
  {[-0.36, 0.36].map((x) => <mesh key={x} position={[x, 0.08, 0.72]} scale={[1, blink, 1]}><sphereGeometry args={[0.16, 32, 32]} /><meshStandardMaterial color={L.accent} emissive={L.accent} emissiveIntensity={1.7} /></mesh>)}
  <mesh position={[0, -0.2, 0.71]} rotation={[0, 0, Math.PI]}><torusGeometry args={[0.16, 0.028, 12, 32, Math.PI]} /><meshStandardMaterial color={L.accent} emissive={L.accent} emissiveIntensity={1.4} /></mesh>
  <mesh position={[0, 0.95, 0]}><cylinderGeometry args={[0.04, 0.04, 0.42, 12]} /><M k="silver" L={L} /></mesh><mesh position={[0, 1.24, 0]}><sphereGeometry args={[0.15, 32, 32]} /><M k="accent" L={L} emissive={L.accent} emissiveIntensity={0.5} /></mesh>
  {[-1, 1].map((s) => <mesh key={s} position={[s * 1.04, 0, 0]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.3, 0.3, 0.2, 40]} /><M k="accent" L={L} /></mesh>)}</group>;};
const Gear = ({L, k, f}: O) => {
  const g = useMemo(() => {const s = new THREE.Shape(); const n = 10; for (let i = 0; i < n * 4; i++) {const a = (i / (n * 4)) * Math.PI * 2; const r = i % 4 < 2 ? 1.3 : 1.0; const x = Math.cos(a) * r, y = Math.sin(a) * r; i ? s.lineTo(x, y) : s.moveTo(x, y);} s.closePath(); const h = new THREE.Path(); h.absarc(0, 0, 0.42, 0, Math.PI * 2, true); s.holes.push(h);
    const x = new THREE.ExtrudeGeometry(s, {depth: 0.36, bevelEnabled: true, bevelSize: 0.05, bevelThickness: 0.05, bevelSegments: 4, curveSegments: 40}); x.center(); return x;}, []);
  return <mesh geometry={g} rotation={[0, 0, f / 40]}><M k={k} L={L} /></mesh>;
};
const Cash = ({f}: O) => {
  const tex = useMemo(() => canvasTex((c) => {c.fillStyle = '#A9C9A4'; c.fillRect(0, 0, 512, 512); c.strokeStyle = '#2F5D3A'; c.lineWidth = 18; c.strokeRect(24, 40, 464, 432); c.fillStyle = '#2F5D3A'; c.beginPath(); c.ellipse(256, 256, 84, 150, 0, 0, 7); c.fill(); c.fillStyle = '#DDEBD5'; c.font = '800 190px Inter, Arial'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.save(); c.translate(256, 264); c.scale(0.55, 1); c.fillText('$', 0, 0); c.restore();}), []);
  return <group rotation={[0.75, -0.45, 0]}>{Array.from({length: 7}).map((_, i) => {const t = pop(f, 30, i * 3); return t > 0 && <group key={i} position={[(i % 2) * 0.1 - 0.05, -0.8 + i * 0.24 + (1 - t) * 2, (i % 3) * 0.06]} rotation={[0, (i % 3) * 0.09 - 0.09, 0]}>
    <Box s={[2.3, 0.21, 1.05]} r={0.03}><meshStandardMaterial color="#E7EBDD" roughness={0.9} /></Box><mesh position={[0, 0.108, 0]} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[2.26, 1.01]} /><meshStandardMaterial map={tex} color="#c4ccc0" roughness={0.95} /></mesh><Box s={[0.36, 0.225, 1.07]} r={0.01}><meshStandardMaterial color="#F6EFD9" /></Box></group>;})}</group>;
};
export const OBJECTS: Record<string, any> = {coin: Coin, key: Key, lock: Lock, hourglass: Hourglass, stopwatch: Stopwatch, gift: Gift, bulb: Bulb, magnifier: Magnifier, trophy: Trophy, rocket: Rocket, candles: Candles, chip: Chipset, robot: Robot, gear: Gear, cash: Cash};
const FLAT = new Set(['candles', 'stopwatch', 'chip', 'robot', 'gift', 'cash']); // readable from the front only: sway, never spin

export const Obj3D = ({e, L, u, f}: P) => {
  const {fps} = useVideoConfig(); const C = OBJECTS[e.name]; const s = Math.round((e.w ?? 640) * u); if (!C) return null;
  const inn = p(f, 0, 26); const flat = FLAT.has(e.name);
  const spinIn = (1 - inn) * (flat ? -1.1 : -4.2);
  const yaw = spinIn + (e.spin === 'full' && !flat ? f / 26 : Math.sin(f / 34) * (flat ? 0.24 : 0.42)) + (e.yaw ?? (flat ? -0.22 : 0.25));
  const t = p(f, (e.actAt != null ? e.actAt - e.at : 0.7) * fps, 22);
  return <div style={{width: s, height: s, filter: L.dark ? `drop-shadow(0 0 ${50 * u}px ${alpha(L.accent, 0.35)})` : `drop-shadow(${-26 * u}px ${40 * u}px ${30 * u}px rgba(20,20,30,.3))`}}>
    <ThreeCanvas width={s} height={s} camera={{position: [0, 0, 6.2], fov: 35}} gl={{alpha: true, antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: L.dark ? 1.05 : 1.2} as any} style={{background: 'transparent'}}>
      <Env /><directionalLight position={[3, 5, 5]} intensity={2.4} /><directionalLight position={[-5, 1, 2]} intensity={L.dark ? 2.2 : 0.8} color={L.dark ? L.accent : '#fff'} />
      <group rotation={[0.16 + 0.05 * Math.sin(f / 27), yaw, 0]} scale={mix(inn, 0.35, 1) * (e.name === 'gift' || (e.name === 'lock' && e.open) ? 0.8 : 1)} position={[0, (e.name === 'gift' || (e.name === 'lock' && e.open) ? -0.25 : 0) + 0.06 * Math.sin(f / 21), 0]}><C t={t} f={f} L={L} k={e.finish ?? L.finish} e={e} /></group>
    </ThreeCanvas></div>;
};
