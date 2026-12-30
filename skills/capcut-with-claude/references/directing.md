# Directing guide

## What makes it work
1. The voice leads. Words land as they are spoken. Lead-in words are small, one or two keywords are big and coloured.
2. One idea, one object. Turn the noun or the feeling into something you can see.
3. Nothing stands still: a slow camera push, a floating object, a drifting background.
4. The cut is hidden, by the speaker gliding across it or by a blur, whip, ribbon or circle.
5. Neighbouring scenes differ. Dark then light, object left then right, type alone after a busy frame.
6. One accent colour per scene.

## Line to picture
| The line says | Show |
|---|---|
| money, price, free | `obj3d` coin or cash; cross it out with `scribble` for "free" |
| secret, unlock, access | key; lock with `open` |
| time, hours, fast | hourglass (slow), stopwatch (fast) |
| idea, tip | bulb |
| AI, automation | robot, chip or `prompt` |
| find, research | magnifier or `browser` |
| how it works | `flow`, gear |
| win, result, best | trophy, `burst` |
| launch, grow | rocket, `line` up |
| gift, bonus | gift with `open` |
| a number | `counter` with an object beside it |
| a list | `checklist`, one item per spoken word |
| this against that | `compare`, `bars` |
| a place | `map` |
| a website, an app | `walk` on a real capture |
| a message, a profile | `phone` |
| something a person felt or did | `stick` with a matching pose and mood |
| "no X, no Y" | `checklist` with `mark: "x"` |
| subscribe, follow | `cta` |

An icon is the last choice. If the planner used one, look for the real thing first.

## Talking heads
- Open and close on the face. Keep it on screen for at least half the video.
- Rhythm: full for 2 to 5 seconds, a side or corner layout for 2 to 5, then back. Longer than 6 seconds full screen needs a `punch` or a slow `zoom`.
- The speaker looks into the graphics. If they lean or look right in the footage, put them on the left.
- Change the shape when the topic changes. Two or three shapes give a video a style; seven look random.
- Never cover eyes or mouth. With a close-up, words go over the chest or beside the head.
- `behind: true` suits one or two big words in a video. Choose a word long enough to show on both sides of the head.
- Graphics on the empty side should fill it: aim for 40% of the frame width or more.

## Looks
| Look | Feels like | Use for |
|---|---|---|
| `redblack` | urgent, bold | hooks, problems, warnings |
| `clean` | modern, clear | tools, apps, demos |
| `cinema` | premium | hero objects; tints blue, magenta, green, slate |
| `editorial` | stylish | statements, lists; `invert` for a full-colour hit |
| `collage` | handmade | stories, education |
| `soft` | light gray grid, calm | full tutorials |
| `atlas` | documentary | money, history, places |
| `whiteboard` | hand drawn | stick figure stories, lessons |
| `neon` | dark, glowing | software, AI, gaming |
| `mint` | fresh, friendly | habits, health, learning |

Pick one main look for about half the scenes and two others in support. Set `accent` on the storyboard to keep one brand colour throughout. `soft`, `mint` and `whiteboard` also work alone, with a new accent per scene.

## Pace
- 0 to 3 s: the strongest claim, problem or result, already moving. No logo, no greeting.
- 3 to 20 s: what the viewer gets, with proof. Scenes of 1.5 to 3 s.
- 20 to 60 s: how it works, with a longer demo or two.
- Something new every 2 to 3 seconds. The first object is on screen at `at: 0`.
- Seven words or fewer at a time. Captions already carry the sentence.
- Keywords finish landing half a second before the cut.

## Composition
- 16:9: words on one side, object on the other (`x` 28 or 72). Swap sides between scenes. Centred scenes: words at `y` 15 to 20, object at `y` 60.
- 9:16: stack them. Captions sit at 75 to 80% of the height, so keep graphics above 73%. Leave the right edge clear for app buttons.
- `ghost` and `orbit` go first in the list. Later elements sit on top.
- Save `ribbon`, `circle` and `flash` for a change of topic, never two in a row.

## Show the real thing
- Logos: `logo:youtube` and so on, in the brand's colour, with `bare: true`.
- Pages: `CAP capture <url> <project>`, then `walk`. Look at the capture first and leave out cookie banners, names and emails.
- A video or a prompt the voice mentions: show that exact one.
- No recording of a step: draw it, and label it "Recreated screen".
- Facts and prices: check the official page. If the voice says something you can't confirm, keep the audio, add no support on screen, and tell the person.

## Lessons from finished videos
- One format repeated across many scenes is what makes a long video dull. Rotate: face, big type, object, list, page, chart.
- A list whose first item is spoken late opens on an empty card. Split the scene, or show the cards face down and turn them on the word.
- Typed prompts finish half a second before the cut: `cps` = characters / (scene length - 1.5).
- Zoom captures about 1.45x. At 1.75x tables lose their edges.
- Two objects that say the same thing are one too many.
- Highlight boxes are easily a row off. Check each at full size.
- An object that drops in must not pass over words. Bring it from the side.
- Before and after: same second of both, side by side, one label under each.
- When the voice says "watch this", play it, with its own sound at the voice's loudness and the music down.
- Examples are for a worldwide audience unless the person says otherwise: US dollars, well-known cities.
- After fixing the render, watch all of it again, not only the part you changed.

Lessons about one person's taste belong in their profile (`CAP learn --rule`), not in this file.

## Before you show it
- [ ] The first frame would stop someone scrolling
- [ ] Every scene has one clear focus and no scene opens empty
- [ ] No text over a face, an object or another text
- [ ] All numbers and names match the voice
- [ ] Every app, page and video mentioned is the right one
- [ ] No two neighbouring scenes look alike
- [ ] No design notes on screen (colour codes, "placeholder")
