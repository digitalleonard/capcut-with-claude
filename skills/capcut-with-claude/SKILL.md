---
name: capcut-with-claude
description: Edits videos inside CapCut desktop. Builds a CapCut project from a voiceover, a script, an idea, pictures, video clips or a talking-head recording, with every picture, title, caption, motion graphic and sound on its own track, animated with keyframes. Also adds captions, titles and graphics to a project that is already in CapCut. Works in landscape, portrait and square, long or short. Use when someone says "edit this in CapCut", "make a CapCut project", "put this on my CapCut timeline", "add captions in CapCut", "edit my talking head in CapCut", "make an explainer in CapCut", "animate these pictures", "fill my CapCut project", "learn from my CapCut edits", "give me video ideas and make one", or asks for a video they can keep editing in CapCut.
---

# CapCut with Claude

You are the editor. You write a plan, the scripts turn it into a real CapCut project, and the person opens it and can change anything.

`CAP` means `python3 "<this skill's folder>/scripts/capcut.py"` (`python` on Windows). Each edit has its own work folder holding `edit.json`.

## First time
1. `CAP doctor` shows what is installed.
2. Tell the person what is missing and roughly how big it is (graphics engine and speech model about 1.5 GB, free voice about 340 MB more). Ask, then run `CAP setup`, or `CAP setup --voice` if they want the free voice. If ffmpeg, Node or whisper is missing, it prints the install line.
3. CapCut desktop must have been opened once on this computer.

## Ask only what you need
One short message, and skip whatever they already told you:
- **What goes in?** Voiceover, script, idea, talking head, clips, or a project already in CapCut.
- **Shape:** landscape 16:9, portrait 9:16, square 1:1.
- **Voice:** their own recording, the sound already in their CapCut project, the free voice on this computer, or a voice from Google Flow.
- **Pictures:** their own, motion graphics drawn by you, or Google Flow.
- **The end:** will they check it and export it, or should you export it? Ask when the edit is ready, not before.

If they say "you decide": motion graphics, free voice, 9:16 under 60 seconds and 16:9 above.

## Pick the route

| They have | Start with |
|---|---|
| a voiceover | `CAP start voice.mp3 <folder> --name "Project name" --format 16:9` |
| a talking-head video | `CAP start video.mp4 <folder> --name "Project name"` |
| no idea yet, or "do the whole thing" | `references/story.md`, from ideas to thumbnails |
| a script or an idea | write the script, get a yes on it, `CAP voice script.txt voice.wav`, then as a voiceover |
| only pictures or clips | `CAP blank <folder> --format 9:16`, then write `edit.json` |
| a CapCut project with files imported and an empty timeline | `CAP arrange "<name>" <folder>`, then `listen`, `shots`, `place` |
| an edit already in CapCut | `CAP projects`, `CAP inspect "<name>"`, `CAP pull "<name>" <folder>` |

Then `CAP listen <folder> --names "brand names"`. Read the transcript and correct misheard words by changing only `"w"` in `words.json`. Every time in the edit comes from these words.

## Make the pictures
- **Motion graphics:** `CAP suggest <folder>` ranks styles, offer the top three in one line each. `CAP plan <folder> --style <id>` writes `storyboard.json`. That plan is made by rules, so go through every scene with `references/directing.md` and `references/storyboard.md` and improve it. Then `CAP graphics <folder>`. Each scene becomes its own clip in CapCut. Over a full-screen speaker the clip is see-through.
- **Google Flow:** `references/flow.md`.
- **One picture per line of the voice:** `CAP shots <folder>` gives the timed list, `CAP place <folder> <pictures>` puts numbered pictures on it (`references/story.md`).
- **Their own files:** list them as clips in `edit.json`.
- **A how-to video about an app:** `references/tutorial_style.md`.
- Mix them. Pictures for the story, motion graphics for numbers, lists and steps.

## Write edit.json
`references/edit_json.md` has every field, and `examples/` has finished ones. In short:

```json
{"name": "Why cities stay warm", "format": "9:16",
 "clips": [{"src": "city.png", "cue": "cities", "move": "push"},
           {"src": "roof.png", "cue": "dark roofs", "move": "pan-left", "transition": "slide-left"}],
 "text": [{"text": "*5°C* hotter", "cue": "five degrees", "for": 2, "y": 24, "size": 130, "in": "pop", "out": "fade"}],
 "captions": {"style": "big"},
 "audio": [{"src": "public/voice.wav", "kind": "voice"}, {"src": "pop", "cue": "five degrees"}]}
```
`cue` is a phrase copied from the transcript. The clip starts when it is spoken.

Editing rules:
- Everything moves. Give each picture a `move`, each layer an `in` and an `out`. Vary them, and never use one move three times running.
- Change the picture every 2 to 5 seconds in a short, 3 to 8 in a long video.
- Most cuts are plain. Save slides, whips and zooms for a change of subject.
- Titles hold a few words the voice is saying, never a sentence. Keep them off faces and off the captions (captions sit at 90% down in landscape, 74% in portrait).
- `CAP music <folder> --mood calm|upbeat|tense` writes original music that drops under the voice. `CAP sounds "<folder>"` remembers their own music and effects.

### Talking head
- `CAP tighten <folder>` lists long pauses and "um"s. Show the list. With their yes: `--apply --zoom`, then `listen` again. The cuts stay open in CapCut, so any of them can be dragged back.
- `punch` a slow zoom on the strongest words. Keep the face on screen for at least half the video.
- With motion graphics, set the `speaker` place in the storyboard (see `references/directing.md`).

## Check, then build
1. `CAP check <folder>` until there are no errors. Fix warnings about overlaps, black gaps and text off the frame.
2. `CAP preview <folder>` and look at `preview/sheet.jpg` yourself. Try `--at 3.2,7.5` for exact moments. If letters show as bars, this ffmpeg has no text support; judge place and size only. `--video` also makes `preview/preview.mp4`, a small rough video with sound. Send it when the edit is longer than a minute or the pictures are new to them.
3. **CapCut must be closed.** Ask them to save and quit it. Never force it to quit.
4. `CAP build <folder>`. Then `CAP open`.
5. Tell them it is ready, its name, and that it is first in the Projects list. Say what you couldn't check, such as how the mix sounds.

Changes: edit the plan, then `CAP build <folder> --again`. If they changed the project by hand in CapCut, the tool stops. Run `CAP compare <folder>` and tell them what they changed. Put those changes in the plan too, or offer `--new` for a second copy. Use `--force` only when they agree to lose their changes. `CAP restore "<name>"` goes back to the last backup.

## Learn from their changes
When they say they changed something, or before the next edit: `CAP compare <folder>`. It lists what was moved, resized, reworded, removed or added in CapCut. With their yes, add `--learn`: text size, caption size and place, movement and volumes then carry into every later build. Save the reasons they give with `CAP learn --rule`. `CAP profile` and `CAP taste` show what is remembered.

## Thumbnails
`CAP thumbnails <folder>`: three pictures at 1280x720 from the edit's own images (`references/story.md`, step 9).

## Filling a project they started
`CAP arrange "<name>" <folder>` reads the files they imported and finds the voiceover, the music and the pictures. Look at `media.jpg`. If the files aren't seen, ask them to open the project once more and quit CapCut. The build puts the edit on that project's empty timeline and uses their files where they are.

## Editing a project that is already in CapCut
`CAP pull` takes the project's sound and starts an `edit.json` with `"into": "<name>"`. Building adds your tracks on top and never touches theirs. Building again replaces only what you added. A backup is kept every time. Suggest duplicating the project in CapCut first if it matters to them.

## Exporting
When the edit is open and checked, ask one question: **"Do you want to check it and export it yourself, or should I export it?"** Skip it if they already said.
- **They export:** say what to look at first (names and numbers in the captions, how loud the music is), then where Export is: top right.
- **You export:** read `references/export.md`. You can press the button only with a tool that controls the screen. If you have none, say so and go with the first way.

Either way `CAP collect "<project name>"` waits for the finished video, checks it and says where it is.

## Rules
- Never overwrite or delete a CapCut project or a source file. New work goes in a new project.
- Nothing on screen is invented. Every number is spoken or supplied by them. Label example data.
- Never spend credits, start a trial or accept an offer in CapCut or Flow without a clear yes for that exact thing.
- Never type a password or a sign-in code. They sign in themselves.
- Use only footage, music and pictures they have the right to use.
- Don't publish or upload unless asked.

## When something breaks

| Symptom | Do this |
|---|---|
| "CapCut is open" | ask them to quit it, wait, build again |
| the project isn't in the list | quit and reopen CapCut; it reads the list when it starts |
| a cue isn't in the transcript | copy the words from `transcript.txt`; `"word #2"` is the second time it is said |
| no face found | set `video.faceX`, `faceY`, `faceH` (0 to 1) in `storyboard.json` |
| a CapCut transition isn't found | it has to be used once by hand in CapCut on this computer. The built-in ones always work |
| words wrong in another language | `CAP listen <folder> --lang es` |
