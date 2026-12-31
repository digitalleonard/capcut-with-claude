# edit.json

Times are seconds. Positions are percent of the frame, `50, 50` is the centre. File paths are relative to the work folder.

## Top level
| Field | Meaning |
|---|---|
| `name` | the name in CapCut's project list |
| `format` | `16:9`, `9:16`, `1:1`, `4:5` |
| `fps` | default 30 |
| `accent` | colour for `*starred*` words and the spoken caption word |
| `duration` | only needed when there is no voice |
| `into` | name of an existing CapCut project to add to |
| `include` | other plans to merge in, such as `graphics.json` |

## When something starts and ends
- Start: `cue` (a phrase from the transcript) or `at`. `offset` shifts a cue. With neither, a clip follows the one before it.
- End: `untilCue`, `until` or `for`. A still picture with no end lasts until the next clip on its layer.

## clips
| Field | Values |
|---|---|
| `src` | picture or video |
| `layer` | `0` is the main picture. `1` and up sit on top |
| `from`, `speed` | where to start in a video, and how fast |
| `fit` | `cover` fills the frame, `contain` shows all of it |
| `x`, `y`, `w` or `h` | place and size in percent, for layers on top |
| `scale`, `rotate`, `opacity` | starting look |
| `in`, `out` | `fade pop zoom rise drop left right spin swing whip-left whip-right none`; `inTime`, `outTime` |
| `move` | `push pull pan-left pan-right pan-up pan-down float sway tilt none`; `amount` 0.5 is gentle, 2 is strong |
| `keys` | your own keyframes: `[{"at": 1.2, "x": 30, "scale": 1.4, "glide": 0.6}, {"cue": "but then", "x": 70}]`. `at` counts from the start of the clip |
| `punch` | quick zoom on a word: `["never", {"cue": "free", "z": 1.25, "for": 2}]` |
| `transition` | into this clip, main layer only: `cut dissolve slide-left slide-right slide-up slide-down whip zoom black`, or `native:<name>` for a CapCut transition this computer already has (`CAP transitions` lists them); `transitionTime` |
| `volume` | 0 to 1. Video on layer 1 and up is silent unless you set it |

All of these become ordinary CapCut keyframes, so they can be moved or removed in CapCut.

## text
`text` (a new line is `\n`, `*word*` takes the accent), `size` (pixels on a 1080 frame, 60 to 150 is usual), `font` (`bold`, `black` or a font file), `color`, `stroke` (`"#000000"` or `["#000000", 0.08]`), `box` (`"#E5484D"` or `["#000000", 0.7]`), `shadow`, `align`, `x`, `y`, and the same `in`, `out`, `move`, `keys` as clips. Letters are about 0.6 of `size` wide, so 13 letters at size 130 fill a portrait frame.

## captions
`{"style": "highlight"}`. Styles: `clean`, `box`, `highlight` (the spoken word is coloured), `big` (three capital words), `word` (one at a time). Also `y`, `size`, `words` per caption, `accent`, and `hide`: `[{"cue": "look at this", "for": 3}]` for moments with other text on screen. In CapCut they are caption clips you can retype.

## audio
| Field | Values |
|---|---|
| `src` | a file, or a built-in sound: `click counter ding draw impact pop riser shimmer swish typing whip whoosh` |
| `kind` | `voice`, `music` (repeats to the end and drops under speech), `sfx` |
| `volume`, `fadeIn`, `fadeOut`, `from` | |
| `duck`, `under` | `false` keeps music level; `under` 0.4 is how low it drops |

## Two more things
- See-through `.mov` files: CapCut expects premultiplied colour. `CAP graphics` takes care of it. For a file made elsewhere that shows hard, blocky glows, convert it once: `ffmpeg -i in.mov -vf "format=yuva444p10le,premultiply=inplace=1" -c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le out.mov`, and add `"premultiplied": true` to the clip so the preview is right too.
- `highlight` and `big` captions make one caption clip per spoken word. For videos over about five minutes use `clean` or `box`, which make one clip per line and are easier to edit by hand.
