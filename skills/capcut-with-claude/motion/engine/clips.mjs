// clips.mjs compiled.json publicDir outDir jobs.json : renders each scene as its own silent clip, all from one bundle
import {bundle} from '@remotion/bundler'; import {renderMedia, renderStill, selectComposition, openBrowser} from '@remotion/renderer'; import fs from 'fs';
const [props, pub, jobsFile] = process.argv.slice(2); const inputProps = JSON.parse(fs.readFileSync(props)); const jobs = JSON.parse(fs.readFileSync(jobsFile));
const serveUrl = await bundle({entryPoint: 'src/index.ts', publicDir: pub}); const chromiumOptions = {gl: 'angle'}; const puppeteerInstance = await openBrowser('chrome', {chromiumOptions});
const o = {serveUrl, inputProps, chromiumOptions, puppeteerInstance}; const composition = await selectComposition({...o, id: 'Main'});
for (const j of jobs) {
  if (j.thumb) {const q = {...o, inputProps: {thumb: j.thumb}}; await renderStill({...q, composition: await selectComposition({...q, id: 'Thumb'}), output: j.out, imageFormat: 'png'}); console.log(j.out); continue;}
  if (j.still != null) {await renderStill({...o, composition, frame: j.still, output: j.out, imageFormat: 'png', scale: j.scale ?? 0.5}); console.log(j.out); continue;}
  const clear = j.clear ? {codec: 'prores', proResProfile: '4444', pixelFormat: 'yuva444p10le', imageFormat: 'png'} : {codec: 'h264', crf: 16, imageFormat: 'jpeg', jpegQuality: 94, pixelFormat: 'yuv420p'};
  await renderMedia({...o, composition, ...clear, muted: true, frameRange: [j.from, j.to], outputLocation: j.out, logLevel: 'error'}); console.log(j.out);
}
await puppeteerInstance.close({silent: true}); process.exit(0);
