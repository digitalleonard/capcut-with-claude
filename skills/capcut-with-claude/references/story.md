# From an idea to a finished video

Use this when they have no script yet, or say "do the whole thing". Stop for a yes at the four places marked **ask**. If they said "you decide everything", choose, say what you chose, and keep going. Spending credits always needs a yes.

## 1. Ideas
Find out what the channel is about and who watches. `CAP profile` may already know. If you can search the web, look at what people ask and what did well lately. Give five ideas, each with a title, one line on why someone would click, and the first sentence of the video. Put your favourite first. **Ask** which one.

## 2. Script
- About 150 spoken words is one minute. Say how long yours will run.
- The first sentence gives the reason to stay. No greeting, no "in this video".
- One idea per sentence, in words they would say aloud.
- Open a question early and answer it near the end.
- Check every fact, name and number. With web search, keep the sources in `sources.txt`. Without it, list what they need to check. Take out anything you can't stand behind.

**Ask** for a yes on the script.

## 3. Voice
Their own recording, `CAP voice script.txt voice.wav`, or a voice made in Flow. Then `CAP start` and `CAP listen`. Everything after this hangs on the timing of the voice, so settle it first.

## 4. Shot list
`CAP shots <folder> --every 4` writes `shots.json` and `shots.csv`: one line per picture with its start, its end and the words spoken over it. Use 3 for a short, 4 to 6 for a long video. Then fill `"prompt"` for every shot. The picture shows what those words mean, not a decoration for them.

## 5. A look they agreed to
Offer three styles in one line each, for example stick figures, 3D animation, cinematic photo, clay models, flat cartoon, watercolour or cut paper. Describe a style in your own words. Don't ask for a living artist, a film or a known character.

If someone appears more than once, make a character sheet first: the same person from the front, the side and the back, on a plain background. Make two versions. **Ask** which one, and use that picture as the reference in every later prompt.

Make one real shot in the agreed style before the rest.

## 6. Pictures
Flow is in `references/flow.md`. Their own generator or files work the same way. Say the number of pictures and the cost first, and **ask**. Start each file name with its shot number: `01_`, `02_`. Look at every picture, and remake wrong hands, broken words and changed faces.

`CAP place <folder> pictures` puts each one on its shot with a gentle move. If the names don't start with numbers, look at the pictures, write each file name into `"picture"` in `shots.json`, and run it again. Videos work too.

## 7. The rest of the edit
Add titles, captions, sound effects and music in `edit.json`. `CAP sounds` lists the built-in sounds. `CAP sounds "<folder>"` remembers a folder with their own music and effects, and `"src": "file name"` finds them from then on. A few well-placed sounds beat one on every cut.

Then `check` and `preview --video`. Send them `preview/preview.mp4` before you build. It is small and rough, but wrong pictures and wrong timing show up in it.

## 8. Build, then learn
Build and open it. When they come back with "I changed some things":
1. Ask them to quit CapCut so it saves.
2. `CAP compare <folder>` lists what they changed. Tell them what you see.
3. With their yes, `CAP compare <folder> --learn`. Sizes, volumes and movement they changed the same way across the video carry over to every later edit. `CAP taste` shows them, `CAP taste --forget` clears them.
4. If they tell you why, save that in their words: `CAP learn --rule "..."`.

## 9. Thumbnails
`CAP thumbnails <folder>` writes a starter `thumbnails.json`. Fill in three different ideas, not one idea in three colours, and run it again.

- `layout`: `side` (words beside the picture), `full` (words over it), `versus` (two pictures, `picture2`), `zoom` (close on one detail, `focus` [x, y] in percent, `zoom` 1.7)
- `text`: four words at most, `*this*` in the second colour, `\n` for a new line. Don't repeat the title.
- `bg`, `color`, `accent`, `flip`, `at` ("top")

Look at `thumbnails_small.jpg`. If you can't read it at that size, nobody on a phone can. For better pictures make new ones in Flow with one large subject and empty space, then add the words here.

## 10. Finish
Ask how they want to end, unless they said so already (`references/export.md`).
