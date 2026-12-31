# Pictures and clips from Google Flow

Flow is Google's image and video maker. The person needs their own Google account with access to it. What it costs and what is free changes, so read what the page says and tell them before you generate.

## Open it in your own browser
People have several browsers, and the wrong one often opens. So:
- **Claude desktop app with a built-in browser pane:** open `https://flow.google.com/` there.
- **Anywhere else:** `CAP flow open` starts a separate Chrome window that belongs to this skill. Their everyday browser isn't touched. The sign-in is remembered for next time.

Tell them which window it is and ask them to sign in there themselves. Wait for them. Never type an email, a password or a code. If Google refuses the sign-in or shows a check, stop and let them deal with it. They can make the pictures in their own browser and give you the files.

The first visit shows Google's welcome and privacy notice. Leave the marketing and research boxes unticked, and let the person read the notice and accept it themselves.

## Work in it
`CAP flow look` prints the page as a numbered list and saves a picture of it. Look at the picture. Then:

| Command | Does |
|---|---|
| `CAP flow click 12` | click item 12 |
| `CAP flow type 7 "a rooftop at dusk..."` | write in box 7 |
| `CAP flow key Enter` | press a key |
| `CAP flow wait 20` | wait, then look |
| `CAP flow text` | the words on the page |
| `CAP flow saved <folder>/pictures 03_roof` | move the finished download into the edit |
| `CAP flow close` | close the window |

Numbers change after every step, so use the latest list. Flow's page changes often. Go by what you see, not by a fixed path.

1. Make a new project in Flow. Set the shape to match the edit and one picture per prompt.
2. Say how many pictures you plan and what the page says they cost. Get a yes.
3. Make one first and show it. Agree on the style.
4. Make the rest one at a time, at a normal pace. Download each and name it in order: `01_`, `02_`.
5. Look at every picture before using it. Remake wrong hands, broken words or a character who changed.

## What a real run showed (December 2026, free account)
- The balance is behind the account picture, top right. The account had 50 credits that refresh daily. One picture on the default model left the balance at 50. Check it again after your first picture, because this can change.
- Shape and number of pictures: settings icon in the chat panel, then Image defaults. It starts at 16:9 with 2 pictures.
- A picture takes about 30 seconds. Open it, press download and pick 2K. That takes 15 to 30 seconds more. 4K asks for a paid plan, so leave it.
- In the desktop app's browser pane, Flow can say "downloaded" while the app is still holding the file. Look for the file in the person's download folder. If it isn't there, ask them to save it from the pane. Don't copy it out of the app's own folders.
- Give titles a `stroke` when they sit on a picture. Plain letters got lost against the hills in this run.
- "Waves of heat" came back as fire. Say what you don't want too: "no fire, no flames, no smoke".

## Same character, same style
Make the character sheet first: front, side and back of the same person on a plain background, two versions, and let them pick. In Flow, add the chosen picture to each new prompt as a reference instead of only describing the person again. Do the same with one finished shot for the style.

Work from `shots.json`: one prompt per shot, and name each download by its shot number. `CAP place` does the rest.

If the credits run out, stop and say how many shots are left. Motion graphics or their own pictures can fill the gaps, or they can go on tomorrow.

## Prompts that match each other
Write one style line and one line per character, and paste them unchanged into every prompt. Then say what this picture shows, the camera and the light. Ask for no words in the picture. Titles go on in CapCut. Leave calm space where a title will sit.

## Voice from Flow
If they want a voice made in Flow, make it there, download it, and start the edit from that file with `CAP start`.
