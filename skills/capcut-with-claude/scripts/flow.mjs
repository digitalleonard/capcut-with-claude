#!/usr/bin/env node
// A separate Chrome window that belongs to this skill. The person signs in to Google themselves; nothing here reads or stores a password.
// open | look | click <n> | type <n> <text> | key <Enter> | text | go <url> | wait <s> | saved <folder> [name] | close
import {spawn} from 'child_process'; import fs from 'fs'; import os from 'os'; import path from 'path';
const HOME = path.join(process.env.CAPCUT_CLAUDE_HOME || path.join(os.homedir(), '.capcut-with-claude'), 'flow'), PROFILE = path.join(HOME, 'browser'), DOWN = path.join(HOME, 'downloads'), PORT = 9417, URL0 = 'https://flow.google.com/'; for (const d of [PROFILE, DOWN]) fs.mkdirSync(d, {recursive: true});
const FLOW = /^https:\/\/(flow\.google\.com|labs\.google)\//;
const die = (m) => {console.error('ERROR: ' + m); process.exit(1);}, nap = (ms) => new Promise((r) => setTimeout(r, ms));
if (typeof WebSocket === 'undefined') die('Node 22 or newer is needed for this');
const CHROME = [process.env.CHROME_PATH, '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', 'C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe', process.env.LOCALAPPDATA && path.join(process.env.LOCALAPPDATA, 'Google/Chrome/Application/chrome.exe'), 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', '/usr/bin/google-chrome', '/usr/bin/chromium'].find((p) => p && fs.existsSync(p));
const tabs = async () => {try {return (await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json()).filter((t) => t.type === 'page' && !t.url.startsWith('devtools'));} catch {return null;}};
async function page() {
  const T = await tabs(); if (!T) die('the Flow window is not open. Run: flow open'); const t = T.find((x) => FLOW.test(x.url)) || T[0] || die('no page open'); const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise((r, j) => {ws.onopen = r; ws.onerror = j;}); let id = 0; const wait = {};
  ws.onmessage = (m) => {const d = JSON.parse(m.data); if (wait[d.id]) {const [r, j] = wait[d.id]; delete wait[d.id]; d.error ? j(new Error(d.error.message)) : r(d.result);}};
  const send = (method, params = {}) => new Promise((r, j) => {wait[++id] = [r, j]; ws.send(JSON.stringify({id, method, params}));});
  const run = async (f, ...a) => {const r = await send('Runtime.evaluate', {expression: `(${f})(...${JSON.stringify(a)})`, returnByValue: true, awaitPromise: true}); if (r.exceptionDetails) die(r.exceptionDetails.exception?.description || 'page error'); return r.result.value;};
  try {await send('Browser.setDownloadBehavior', {behavior: 'allow', downloadPath: DOWN});} catch {await send('Page.setDownloadBehavior', {behavior: 'allow', downloadPath: DOWN}).catch(() => {});}
  return {t, send, run, end: () => ws.close()};
}
const list = () => {const out = []; let n = 0; document.querySelectorAll('[data-cce]').forEach((e) => e.removeAttribute('data-cce'));
  const all = (r, q) => [...r.querySelectorAll(q), ...[...r.querySelectorAll('*')].filter((x) => x.shadowRoot).flatMap((x) => all(x.shadowRoot, q))];
  for (const e of all(document, 'button,a,textarea,input,[contenteditable=true],[role=button],[role=menuitem],[role=option],[role=tab],[role=combobox],[role=textbox],img,video')) {const b = e.getBoundingClientRect(); if (b.width < 8 || b.height < 8 || b.bottom < 0 || b.top > innerHeight || getComputedStyle(e).visibility === 'hidden') continue; if (e.tagName === 'IMG' && b.width < 90) continue;
    e.setAttribute('data-cce', ++n); out.push(`[${n}] ${(e.getAttribute('role') || e.tagName).toLowerCase()} ${Math.round(b.x)},${Math.round(b.y)} ${Math.round(b.width)}x${Math.round(b.height)}  ${(e.getAttribute('aria-label') || e.placeholder || e.innerText || e.alt || e.value || '').trim().replace(/\s+/g, ' ').slice(0, 90)}${e.disabled ? '  (disabled)' : ''}`);} return out.join('\n');};
const spot = (n) => {const at = (r) => r.querySelector(`[data-cce="${n}"]`) || [...r.querySelectorAll('*')].filter((x) => x.shadowRoot).map((x) => at(x.shadowRoot)).find(Boolean); const e = at(document); if (!e) return null; e.scrollIntoView({block: 'nearest'}); const b = e.getBoundingClientRect(); return [b.x + b.width / 2, b.y + b.height / 2];};
const [cmd = 'open', ...A] = process.argv.slice(2);
if (cmd === 'open') {
  if (!CHROME) die('Google Chrome is needed for the Flow option');
  if (!(await tabs())) {spawn(CHROME, [`--user-data-dir=${PROFILE}`, `--remote-debugging-port=${PORT}`, '--remote-debugging-address=127.0.0.1', '--no-first-run', '--no-default-browser-check', '--window-size=1360,900', A[0] || URL0], {detached: true, stdio: 'ignore'}).unref(); for (let i = 0; i < 40 && !(await tabs()); i++) await nap(300);}
  if (!(await tabs())) die('the window did not start'); console.log('The Flow window is open. It is separate from the everyday browser.\nAsk the person to sign in to their own Google account in THAT window, then run: flow look'); process.exit(0);
}
const p = await page(); const {send, run} = p;
const click = async (n) => {const c = await run(spot, n); if (!c) die(`no item ${n}; run look again`); await nap(120); const q = {x: c[0], y: c[1], button: 'left', clickCount: 1}; await send('Input.dispatchMouseEvent', {...q, type: 'mouseMoved', button: 'none'}); await send('Input.dispatchMouseEvent', {...q, type: 'mousePressed'}); await send('Input.dispatchMouseEvent', {...q, type: 'mouseReleased'}); await nap(700);};
const look = async () => {const r = await send('Page.captureScreenshot', {format: 'jpeg', quality: 70}); const f = path.join(HOME, 'look.jpg'); fs.writeFileSync(f, Buffer.from(r.data, 'base64')); const u = await run(() => location.origin + location.pathname); if (/accounts\.google\.com/.test(u)) console.log('This is the Google sign-in page. The person must sign in themselves.'); else if (FLOW.test(u) && await run(() => !/\bsign in\b|\bcreate with\b/i.test(document.body.innerText) && !!document.querySelector('textarea,[contenteditable=true],[role=textbox],img'))) fs.writeFileSync(path.join(HOME, 'signed-in'), '1'); console.log(`${u}\n${await run(list)}\npicture: ${f}`);};
if (cmd === 'look') await look();
else if (cmd === 'click') {await click(A[0]); await look();}
else if (cmd === 'type') {
  if (await run((n) => {const e = document.querySelector(`[data-cce="${n}"]`); return !!e && (e.type === 'password' || /accounts\.google/.test(location.host));}, A[0])) die('sign-in fields are for the person to fill in');
  await click(A[0]); await send('Input.insertText', {text: A.slice(1).join(' ')}); await nap(400); await look();}
else if (cmd === 'key') {const K = {Enter: 13, Escape: 27, Tab: 9, Backspace: 8}[A[0]] || die('keys: Enter Escape Tab Backspace'); for (const type of ['keyDown', 'keyUp']) await send('Input.dispatchKeyEvent', {type, key: A[0], code: A[0], windowsVirtualKeyCode: K, ...(A[0] === 'Enter' && type === 'keyDown' ? {text: '\r'} : {})}); await nap(700); await look();}
else if (cmd === 'text') console.log((await run(() => document.body.innerText)).slice(0, 6000));
else if (cmd === 'go') {const u = new URL(A[0]); if (!/(^|\.)google(\.com)?$/.test(u.hostname) && u.hostname !== 'labs.google') die('this window is only for Google Flow'); await send('Page.navigate', {url: u.href}); await nap(3500); await look();}
else if (cmd === 'wait') {await nap(Math.min(60, +A[0] || 10) * 1000); await look();}
else if (cmd === 'saved') { // move finished downloads into the edit
  const to = path.resolve(A[0] || die('give a folder')); fs.mkdirSync(to, {recursive: true}); const f = fs.readdirSync(DOWN).filter((x) => !/\.(crdownload|tmp)$|^\./.test(x)).sort((a, b) => fs.statSync(path.join(DOWN, a)).mtimeMs - fs.statSync(path.join(DOWN, b)).mtimeMs); if (!f.length) console.log('nothing downloaded yet');
  f.forEach((x, i) => {const o = path.join(to, A[1] ? `${A[1]}${f.length > 1 ? '_' + (i + 1) : ''}${path.extname(x)}` : x); if (fs.existsSync(o)) die(`${o} already exists`); fs.copyFileSync(path.join(DOWN, x), o); fs.unlinkSync(path.join(DOWN, x)); console.log(o);});}
else if (cmd === 'close') {await send('Browser.close').catch(() => {}); console.log('Closed. The sign-in is kept for next time.');}
else die('commands: open look click type key text go wait saved close');
p.end(); process.exit(0);
