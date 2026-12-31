# Exporting from CapCut

CapCut makes the final video. There is no command for it, so somebody has to press Export: the person, or you if you have a tool that controls the screen (computer use). Without one, ask them to press it, then run `collect`.

## Two ways to end
Ask once, when the edit is ready: do they want to check and export it, or should you?

**They export.** Say: "It's ready in CapCut as '<name>', first in the list. Play it once, listen to the music under the voice, change anything you like, then press Export at the top right." Offer to check the file afterwards with `collect`.

**You export.** Follow the steps below, then give them the finished file and say which frames you looked at.

## Pressing it yourself (Mac, CapCut 10)
1. The project is built and CapCut was opened after the build. Open the project: it is first in the list on the Home screen.
2. Check the picture before exporting: title at the top, the right shape (9:16 and so on), all tracks there.
3. Click Export, top right of the editor. The Export window shows name, folder, resolution, frame rate and length. Read them back to yourself. Leave the person's settings alone unless they asked for something else.
4. Don't turn on anything with a purple gem next to it, "Sync exported videos to space", or any offer. Those need a paid plan or use credits. If CapCut says the project needs Pro, stop and tell the person what it named.
5. Click Export in that window. Leave CapCut on screen while it works.
6. Run `CAP collect "<project name>"`. It waits up to 50 seconds; run it again for a long video.

## The Export window stays open
On the Mac this was built on, CapCut wrote the whole video in seconds and then the Export window just stayed there, with the file still in a hidden folder. Cancel did nothing. The cause is unknown. `collect` finds that file, checks its length against the project, and copies it to the normal export folder. Then the person can close CapCut; the project itself is already saved. If CapCut won't quit while that window is open, they can use Force Quit.

Exporting the same project twice: pass `--after <seconds since 1970>` with the time you pressed Export, so an older video isn't picked up.

## Look before you say it is done
Take a few frames from the exported file with ffmpeg and look at them, above all the captions and any see-through graphics. Say what you checked. You can't hear the mix, so ask them to listen once.
