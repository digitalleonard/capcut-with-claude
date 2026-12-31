# CapCut with Claude

Claude edits your video, and the result is a normal CapCut project. Every picture, title, caption and sound sits on its own track with its own keyframes. Open it, change what you like, export it.

![Frames exported from CapCut](docs/talking_head.jpg)

*Frames from a CapCut export. The presenter is a cartoon drawn for this page.*

## What you can give it

- A voiceover. Claude listens to it and puts pictures or motion graphics on the words.
- Nothing yet. Claude suggests video ideas, and you pick one.
- A script, or only an idea. Claude writes the script with you and reads it aloud with a free voice that runs on your computer.
- A talking-head video. It cuts long pauses if you want that, zooms in on strong lines, adds captions, and can move you into a circle or a corner while graphics explain what you are saying.
- Your own pictures and clips.
- A CapCut project where you only imported your files. Claude finds the voiceover and puts every picture on the words it belongs to.
- A project that is already in CapCut. Claude adds captions, titles and graphics on new tracks and leaves yours alone.

## What it does along the way

- Makes a timed shot list from the voice, so you know which picture goes where.
- Offers styles and a character sheet before the pictures are made.
- Builds a small preview video you can watch before CapCut opens.
- Reads what you changed in CapCut and, if you agree, uses that in the next edit.
- Uses your own folder of music and sound effects.
- Makes three thumbnails.
- At the end you choose: check it and export it yourself, or let Claude export it.

There is a list of [prompts to copy](docs/prompts.md).

It works in landscape, portrait, square and 4:5, for shorts and longer videos.

![A short made from a script](docs/short.jpg)

## Where the pictures come from

Motion graphics are drawn by code on your computer, so they cost nothing. If you have access to Google Flow, Claude can open Flow in its own browser window, wait for you to sign in, make the pictures there and bring them into the edit. Your everyday browser isn't touched. You can also hand over your own files, or mix all three.

## Install

It runs on Mac and Windows. If something doesn't work on your computer, [open an issue](https://github.com/digitalleonard/capcut-with-claude/issues) with your CapCut version and the message you got.

### Claude Code (terminal, or the Code tab in the desktop app)

```
/plugin marketplace add digitalleonard/capcut-with-claude
/plugin install capcut-with-claude@capcut-with-claude
```

Start a new session after that. Claude Code needs a paid Claude plan.

### Claude desktop app, in a normal chat

1. Download `capcut-with-claude.mcpb` from [Releases](https://github.com/digitalleonard/capcut-with-claude/releases/latest).
2. Open the Claude desktop app, then Settings, Extensions, and drag the file in.
3. Start a chat and say "Use CapCut with Claude. Is everything installed?"

Claude's [pricing page](https://claude.com/pricing) lists desktop extensions on the Free plan too. Free accounts have lower usage limits, so start with a short video.

### What will not work

Pasting this link into Claude on the web or on a phone. Those chats run on Claude's servers and can't reach CapCut on your computer.

## Try it

> Make a 30-second portrait video in CapCut about why cats purr. You decide everything.

> Edit this talking head in CapCut: my_video.mp4. Cut the pauses and add captions.

> Add captions to my CapCut project called "March vlog".

> Here are eight pictures and a voiceover. Put them on a CapCut timeline and animate every picture.

Claude builds the project, tells you its name, and it is first in CapCut's list. Close CapCut before each build, because CapCut writes over changes made while it is open.

## What you need

- A Mac or a Windows PC with CapCut desktop, opened at least once. It was built with CapCut 10.0.0 on an Apple Silicon Mac.
- ffmpeg, Node.js, whisper.cpp and Python 3. On a Mac: `brew install ffmpeg node whisper-cpp python`. On Windows: `winget install Gyan.FFmpeg OpenJS.NodeJS.LTS Python.Python.3.13`, and the setup fetches whisper by itself.
- About 1.5 GB for the graphics engine and the speech model, downloaded once. The free voice is about 340 MB more. Claude asks before it installs anything.
- Google Chrome, only for the Flow window.

## Your projects are safe

New work always goes into a new project. When Claude adds to a project you already have, it saves a backup inside that project's folder first, and you can ask it to go back. If you changed something by hand after Claude built it, it stops and asks before building again.

## Limits

- CapCut has no official way in for other programs. This writes CapCut's project files directly, so a CapCut update could break it until this is updated too.
- Transitions and animations are made with keyframes. CapCut's own effects and templates are not included. You can also use CapCut's own transitions, once you have used one in a saved CapCut project on your computer. Ask Claude which ones it can see.
- A scene where you appear in a circle or a corner arrives as one finished clip. You can move or cut it in CapCut. To change what is inside, ask Claude.
- The longest edit exported in testing was 8.5 minutes, with 824 clips on the timeline. Drawing the graphics takes most of the time on a video that long.
- Claude can press Export for you only if it has a tool that controls your screen. Otherwise you press it, and Claude can check the finished file.
- Claude can't hear the mix. Listen once before you post.
- Flow's website changes often, and what it costs depends on your Google plan.

## Licence

MIT. The graphics engine uses [Remotion](https://www.remotion.dev/license), which is free for individuals and companies of up to three people and paid for larger ones. Everything else is in [CREDITS.md](CREDITS.md).

This is an independent project by Creator Frame. It isn't made or endorsed by Anthropic, CapCut or Google.
