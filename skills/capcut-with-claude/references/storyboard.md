# storyboard.json reference

Positions `x`, `y` are the element's centre in percent of the frame. Widths `w`, `h` are pixels on a 1080-short-side frame (1920x1080 or 1080x1920). Times are seconds from the start of the scene.

## Top level
`look`, `accent` ("#RRGGBB"), `introEnd` (s), `captions` (true: every scene; "speaker": only when the face is full screen), `soundEffects` (default true), `music` {src, volume 0.09; use 1 for a track made by `CAP music`}, `watermark`, `tail` (extra seconds at the end), `video` {faceX, faceY}, `sfx` [{name, at}] with absolute times, `scenes`.

Music must be a file the user has rights to, copied into `public/`.

## Scene
| Field | Values |
|---|---|
| `id` | short unique name |
| `from` | the first spoken words of the scene, exactly as in the transcript. Not needed on the first scene. Or `start` in seconds |
| `look`, `tint`, `invert`, `accent` | override the main look |
| `backdrop` | grid, gridlit, paper, arcs, bokeh, burst, rays, rain, dots |
| `transition` | into this scene: blur, whip, whipup, zoom, ribbon, circle, flash, cut |
| `camera` | push (default), pull, left, right, drift, none |
| `speaker` | talking head only. "place shape size", see below. Default `full` |
| `moves` | [{cue or at, to: "right circle"}]: the speaker changes place or shape inside the scene |
| `punch` | [{cue or at, z: 1.15}]: a quick push in on a word, `full` only |
| `zoom` | [from, to], a slow zoom on the face |
| `captions` | false hides captions in this scene |

A scene lasts until the next one starts. With a talking head on both sides of a cut, the speaker glides across it (`transition: "glide"`, the default there).

## The speaker
`"left circle 1.1"` is a place, a shape and a size. All but the place can be left out.

- Places: full, left, right, center, pip-tl, pip-tr, pip-bl, pip-br, none. In 9:16 `left` is the bottom half and `right` is the top half.
- Shapes: rounded, square, circle, arch, hexagon, diamond, blob, wide, tall, cutout.
- Size: 0.5 to 1.6.
- For exact control use an object: `{"at": "left", "shape": "arch", "size": 1.1, "x": 24, "y": 46, "tilt": -2}` with `x`, `y` in percent.

The crop follows the face. Set `video.faceX`, `video.faceY` and `video.faceH` (0 to 1) if it was not found.

## Every element
`type`, `x`, `y`, `rotate`, `float` (true), `enter` (rise, pop, left, right, up, down, none), `behind` (behind the speaker), `sfx` ("none", or whoosh whip swish pop click typing impact riser ding shimmer counter draw).

Timing: `cue` ("a spoken phrase in this scene", or "word #2") or `at`. To leave early: `outCue` or `out`. List items, messages, nodes, levels, pins, zooms and boxes also take `cue` or `at`.

## Text
- `headline`: `lines` ["plain *keyword* ~soft~", "**huge**"], `size`, `align` (left, center, right), `motion` (rise, letters, mask), `underline`. Words sync to the voice by themselves when they match it. With `align: "left"`, `x` is the left edge.
- `counter`: `to`, `from`, `prefix`, `suffix`, `decimals`, `label`, `dur`, `color`, `size`
- `chip`: `text`, `variant` (pill, tape, select, outline, dark, box), `size`
- `ghost`: `text`, giant and faded, for behind things. `size`

## Objects
- `obj3d`: `name`, `w` (600-900), `finish` (gold, silver, dark, clay, accent), `spin` ("full"), `symbol` (coin and chip: "$", "₿", "AI"), `open` (lock, gift), `actCue` (when it opens), `trend` (candles: up, down). Names: coin key lock hourglass stopwatch gift bulb magnifier trophy rocket candles chip robot gear cash
- `icon`: `name` (lucide name, or `logo:telegram`), `label`, `w`, `bare`
- `image`: `src` (in `public/`), `w`, `h`, `frame` (card, polaroid), `treat` (bw, duotone). Transparent PNGs look best without a frame. `marks` [{cue or at, x, y, w, h in percent of the image, `box`: true for an outline, `color`}] draws a highlighter on a `card` image
- `orbit`: `w`, `rings`. `blob`: `w`, `color` (accent, accent2). `burst`: `x`, `y`, confetti

## Data
- `line`: `data` [numbers] or `trend` (up, down), `title`, `w`, `h`
- `price`: `candles` [[open, close, low, high]], `levels` [{kind: support|resistance|entry|tp|sl, label, price, cue}], `w`, `h`. Use the user's real levels
- `bars`: `items` [{label, value, hot}], `prefix`, `suffix`
- `checklist`: `items` [{text, mark: check|x, icon, cue}], `title`, `card`, `size`
- `compare`: `left` and `right` {title, points[], cue}, `stack` (true for 9:16, with `w` 900)
- `flow`: `nodes` [{label, icon, cue}], `vertical` (true for 9:16), `nodeW`, `gap`
- `map`: `country` ("Japan" or a list), `light` [{country, cue}] to light each country as it is named, `x`, `zoom`, `pins` [{lonlat: [lon, lat], label}], `routes` [{from: [lon, lat], to: [lon, lat]}]
- `progress`: `label`, `to`, `dur`

## Process demos
- `prompt`: AI chat box. `text` (typed), `title`, `reply` [lines], `cps` (typing speed)
- `browser`: `url` (typed), `src` (screenshot) with `scroll` (percent of its height), or a drawn page. `w`, `h`
- `phone`: `screen`: `chat` (`title`, `messages` [{text, me, cue}]), `profile` (`name`, `handle`, `stats` [[number, label]], `bio` [], `button`, `highlight`: bio|button|grid, `highlightCue`), `list` (`title`, `value`, `rows` [{label, value, up, icon, cue}]), `image` or `video` (`src`). `w` 440-520, `tilt`, `dark`
- `terminal`: `lines` ["$ typed command", "output", "✓ done"]
- `cursor`: `path` [{x, y, at, click}]
- `arrow`: `from` [x, y], `to` [x, y], `bend`, `solid`, `color` ("accent")
- `scribble`: `kind` (circle, underline, cross, box), `w`, `h`

- `walk`: a guided tour of a page. `src` (a capture in `public/`), `device` (browser, laptop, window), `url`, `label` ("Real page" or "Recreated screen"), `w`, `h`, `stops` [{cue, x, y, s, w, h, click}]: the cursor goes to `x`, `y` in percent of the capture, the page zooms to `s`, and `w`, `h` draw a highlight box; `px`, `py` park the cursor beside a small number instead of on it

### Rebuilt screens and the slanted camera
How to use them well is in `references/tutorial_style.md`.
- `chat`: an AI chat app drawn from scratch. `text` (typed; `**marked**` gets a coloured band, `\n` a new line), `greeting`, `model`, `cps`, `send` (false leaves it typed), `sendCue`, `size`, `w`, `items` [text, or {text, done: true}, or {file, text, src or icon}], each with an optional `cue`
- `timeline`: `CAP timeline "<CapCut project>" <folder>` writes `timeline.json` from a real project; the element reads it (`data` for another file). `lit` [{cue, track}] lights a row when it is named: Text, Pictures, Voice, Music, Sounds. `show` seconds in view, `spans` [{cue, show}] zooms out or in, `play` [from, to] and `playFor` move the playhead
- `wall`: `srcs` (pictures in `public/`), `label` with a counter, `fill` seconds, `cols`, then `focus` (which one) and `focusCue`, `swaps` [{cue, src, label}]
- `receipt`: `title`, `items` [{label, value, icon, cue}], `total`, `totalLabel`, `totalCue` (blurred until then)
- **Any element** takes `angles` [{at or cue, glide, rx, ry, rz, s, x, y}] to lean it in 3D, and `soft` (left, right, both) to blur that side. It works on `footage` too, so a real screen recording can lean

## Characters
- `stick`: `pose` (stand, point, up, think, cheer, shrug, sad, sit, hold, push), `mood` (calm, happy, sad, shock, angry), `h`, `say` (speech bubble), `prop` (icon name in the hand), `walkFrom` (percent, walks in from there), `talk`, `scarf` (colour), `poses` [{cue, pose, mood}] to act through the line

### Cartoon scenes: `toon` and `level`
`toon` fills the frame with a drawn place, props and characters, seen through a camera. Give the scene nothing else, except a counter or a chip when a number needs it. `CAP catalog` prints every set, prop, pose and mood.

```json
"cast": {"you": {"hair": "tuft", "wear": "apron", "top": "#5b8fb0"}, "chef": {"hat": "chef", "beard": true, "wear": "coat", "top": "#fff", "skin": "#c98a5e"}},
"scenes": [{"id": "s02", "from": "You are nineteen", "transition": "cut", "elements": [{"type": "toon", "set": "dishpit", "time": "night", "shot": "medium", "cam": "push",
  "cast": [{"who": "you", "x": 40, "pose": "work", "mood": "tired", "hold": "dish", "poses": [{"cue": "coming", "pose": "headhands", "mood": "shock", "hold": ""}]}],
  "props": [{"name": "plates", "x": 27, "y": 960, "n": 18, "every": 0.09}]}]}]
```

- Top level `cast` holds each look once, so a character stays the same in every scene: `hair` (none, tuft, short, side, long, bun, curly, balding), `hairColor`, `skin`, `wear` (hoodie, tee, shirt, suit, apron, coat), `top`, `pants`, `shoes`, `tie`, `apron`, `hat` (chef, cap, hardhat, crown, headphones, grad), `hatColor`, `glasses`, `beard`. A scene can change any of them.
- In a scene: `who`, `x` (percent), `y` (where the feet are, 740 at the back wall to 1080 at the front, default 960), `s` size, `pose`, `mood`, `hold` (phone, paper, cash, cup, plate, dish, mic, knife, pan, book, trophy, case, bag, key, ticket), `look` (-1 left to 1 right), `view: "back"`, `talk`, `walk` (percent to walk in from), `sweat`, `front` (in front of everything), `poses` [{cue, pose, mood, hold, look}].
- `set`, `time` (day, dusk, night, dim), `shot` (wide, medium, close, or {x, y, z} to look at one spot), `on` (who the camera follows), `cam` (push, pull, left, right, still), `without` (set props to leave out), `glow` [[x, y, radius]] for extra pools of light.
- `props`: `name`, `x` (percent), `y` (base, in pixels of 1080), `s`, `flip`, `r`, `front`, `cue`. Options: `paper` title, text; `clock` hour, min; `money` n; `plates` n, every; `whiteboard` text, dark, down; `monitor` down; `window` sky; `sign` text; `car` drive, color; `crowd` n, calm, dark; `opening` looks through a window at the set.
- Something missing? Draw it: write `public/art/thing.svg` (thick #211c26 outline, flat colors, 6 px lines at 400 px) and use `{"name": "svg", "src": "art/thing.svg", "w": 400, "h": 400}`.
- `level`: `n`, `of`, `title`, `label` ("Rank 3", "Day 40"). Black card with a row that fills up. Only when they ask for it: a `lowerthird` over the `toon` (title, sub "Chapter 1", x 21, y 17) looks fresher.

## Tutorial
- `step`: `n`, `title`
- `footage`: `src` (in `public/`), `from` (seconds into the recording), `rate`, `w` (leave out for full screen), `zooms` [{at, x, y, s}], `boxes` [{at, out, x, y, w, h}] in percent of the recording, `muted`
- `lowerthird`: `title`, `sub`
- `cta`: `text`, `done`, `icon`, `press` (seconds until it is clicked)
