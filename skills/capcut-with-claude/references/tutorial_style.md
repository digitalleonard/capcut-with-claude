# Tutorials that look better than a screen recording

For how-to videos about an app, a website or an AI tool. Record the real screen only where proof matters. Rebuild the other steps as clean, large graphics so people can read them on a phone.

## Real or rebuilt

| Moment | Use |
|---|---|
| "it really works", a result, a setting people must find | the real recording, zoomed until the field or button fills a third of the screen |
| typing a prompt, an answer coming back, a permission box | `chat`, rebuilt |
| a CapCut timeline | `timeline`, drawn from their real project with `CAP timeline` |
| many pictures being made | `wall` |
| what it cost | `receipt`, with real numbers only |
| installing something | `terminal`, or `chat` with `items` |

A rebuilt screen shows only what really happens in the app: the same steps and answers, just shorter. Use neutral colours and no logo that isn't theirs to use. Never rebuild a result, a view count or a price that isn't true.

## How the camera behaves
- **Open on the result.** Show it flat for half a second, lean into it with `angles`, drift for two or three seconds, and come back flat. Use the lean two or three times in a video. After that it stops being special.
- **Lean:** `rx` 10 to 20, `ry` 15 to 30, `rz` 2 to 6, `s` 1.2 to 1.6. `soft` blurs the far side. The next lean goes the other way.
- Keep text flat while people have to read it.
- A slow push-in on every rebuilt screen (`"camera": "push"`).

```json
{"type": "timeline", "at": 0, "soft": "left", "angles": [
  {"at": 0.5, "glide": 0.6, "rx": 16, "ry": -24, "rz": 4, "s": 1.4, "x": -5},
  {"at": 1.2, "glide": 3, "rx": 14, "ry": -18, "rz": 3, "s": 1.5, "x": -9},
  {"at": 4.2, "glide": 0.8, "rx": 0, "ry": 0, "rz": 0, "s": 1}]}
```

## Making a step clear
- Say it, then show it, in the same second. Rows light up when they are named (`lit`), and the important line of a prompt is marked (`**like this**`).
- One action per scene. The viewer looks at one thing.
- Numbered steps (`step`) every 30 to 60 seconds, with a short word for each.
- Show the full prompt long enough to read, and say where to copy it.
- Hold one answer back, such as the cost or the finished video, and give it near the end.
- Change something every 2 to 4 seconds: the camera, a line, a tick.

## A shape for 3 to 5 minutes

| Time | What |
|---|---|
| 0:00 | the finished result and what they will be able to do |
| 0:10 | what they need, on one screen |
| 0:25 | install: the prompt, the answer, the check |
| 1:10 | first real use, start to finish |
| 2:30 | changing it: ask for a fix, or fix it by hand |
| 3:20 | export, by them or by Claude |
| 3:50 | the finished video, what it cost, one next step |

## Look
`"look": "studio"` is dark with a soft light from below. Set `"accent"` to the channel's own colour. A light look works as well. Pick one and keep it for every rebuilt screen in the video.
