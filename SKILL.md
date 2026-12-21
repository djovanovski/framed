---
name: framed
description: Make App Store and Google Play screenshots and a short voiced promo video for an iPhone, iPad or Android app, from the Simulator, an Android device or existing screenshots. Use when the user asks for App Store screenshots, store pictures, an App Store header or search results picture, a Google Play feature graphic or banner, an App Store app preview video, a promo video, an app video with a voice, or asks for Framed. Runs on the user's own Mac with a free local voice (Kokoro); no API key needed.
---

# Framed: store pictures and a voiced video

`aso` turns raw screenshots plus one short headline each into store pictures (iPhone
1320x2868, iPad 2064x2752, iPhone Duo 2853x2007, Android 1080x1920), the wide store pictures (App Store header and search results, Google Play feature graphic) and a vertical video (1080x1920) that reads the headlines aloud. You write the settings,
the commands do the rendering.

Below, `FRAMED` means `bin/framed` in the folder that holds this file. Use its full path and run it
from the app's project folder.

This file is the short part. The rest is in `guide/`, next to it. Read only the file you need, with your Read tool, before you start on that part:

| The user wants, or you are about to | Read |
|---|---|
| Store pictures, iPhone Duo, an app that runs sideways, upload help | `guide/pictures.md` |
| The five-step set that sells, with the flowing band (`/framed:viral`) | `skills/viral/SKILL.md` |
| A video, an ad or the App Store's own video (App Preview) | `guide/video.md` |
| The App Store header or search picture, the Google Play feature graphic | `guide/banners.md` |
| Open the app and take screenshots | `guide/capture.md` |
| Another language | `guide/languages.md` |

## Rules

- Write only what the app really does. Check the claims in one go: one search in the app's
  project or store text for what the screens show. Do not read the whole project, and nothing outside it. Not settled by then? Ask the
  user or leave the claim out. No invented numbers, ratings, awards, medical claims or competitor names. If a feature is still simulated or
  unfinished, tell the user and leave it out.
- Show before you ask: run the command with `preview` (`FRAMED shots preview`, `FRAMED ad preview`). In a few seconds it makes one small picture of
  everything and prints where it is. Nothing in the project changes. Look at it yourself first, fix what is cut off or hard to read and run it
  again. When it is right, `open` it on the user's screen and ask for their yes to what they see. Only then make the final set.
- Ask before downloading or installing anything, and say the size.
- Never type, read or ask for a password, and never buy anything.
- Never ask for App Store keys. Framed does not upload: the user does that.
- Talk to the user in short, plain sentences: what you need from them, and one question at a time where you can. No settings names, file paths or
  commands unless they help the user or the user asks.
- Never post or commit unless the user asks for it.
- Only `FRAMED` makes the pictures and videos. If it fails, show the user its error and fix the cause; never draw them yourself
  some other way, with Python, ImageMagick or anything else.
- If `marketing/aso.json` already exists, read it and change only what was asked. A new project has none yet.
  See what is there with exactly `ls -a . marketing marketing/raw 2>/dev/null; true`, and open the file only if it is listed. Do not add a
  `cat` to that command: one that fails shows up in red and looks like a crash to the user.

## 1. Check the Mac

Pictures need macOS, Python 3.9 or newer and Google Chrome (`$CHROME` points at another copy).
`framed snap` needs Xcode, or Android Studio for Android. A video needs nothing more; only its voice has to be installed, if the user wants one.
Chrome crashes inside an agent's sandbox (Codex's too), so if yours has one, ask the user to let `FRAMED` run outside it.

## 2. Learn the app

Find in the project: the app's name, its icon (largest PNG in `AppIcon.appiconset`), its main
colours, and what it does. Look at the existing screenshots before writing about them.

Only a folder with screenshots, and no project? Work in that folder. Look at every picture, take the colours from
them, and ask the user for the app's name and what it does. There is no code to check a claim against, so write
only what the screens show or the user told you. If they want new screenshots taken, ask where the project is.

## 3. Write `marketing/aso.json`

Use your Write tool for it, not the shell.

```json
{
  "shots": {
    "raw": "marketing/raw",
    "out": "marketing/screenshots",
    "base_locale": "en-US",
    "devices": ["iphone"],
    "theme": {
      "bg": "#0B1020", "fg": "#FFFFFF", "muted": "#A9B0C3",
      "grad": ["#7CC4FF", "#8EF0C8"]
    },
    "slides": [
      {"name": "01_iphone69_home", "raw": "home",
       "line1": "See your week", "line2": "at a glance", "sub": "Every habit on one screen", "focus": [0.04, 0.18, 0.96, 0.42]}
    ]
  },
  "video": {"hook": "Lost track again?", "slides": [1, 2, 3, 4], "tone": "playful"}
}
```

What `FRAMED` makes can be made again, so offer to put `marketing/screenshots*/` and `marketing/video/` into the project's
`.gitignore`. Not `marketing/raw/`: without the captures nothing can be made again.

- `devices`: any of `iphone`, `ipad`, `duo`, `android`. The same slides are drawn for each one, in its own
  size. Include only devices the app really supports. Google Play takes at most
  8 phone pictures, and wants at least 4.
- `slides`: 4 to 10, in store order, strongest first. `raw` is the PNG's name without `.png`.
  `name` must keep the `NN_iphone69_word` form; `iphone69` becomes `ipad13`, `duo` or `android` by itself.
- `line1` is in the text colour and `line2` in the `grad` colours. Together they are one
  sentence, and the video reads exactly that. Up to about 20 characters each.
- `sub` is a small extra line, pictures only.
- `theme`: six-digit hex from the app itself. `fg` and both `grad` colours must be easy to read
  on `bg`.

## 4. Get the screenshots

If the user has plain screenshots, copy the PNGs into `marketing/raw/` and leave the originals where they are. Plain means the app's
screen only: no headline, phone frame or mock-up. iPad screenshots go in `marketing/raw/ipad/`, iPhone Duo ones (open, 2853x2007) in `marketing/raw/duo/` and
Android ones in `marketing/raw/android/`, with the same file names.

Use screens with realistic sample data. Real people's or customers' details, or you cannot tell? Ask before using them. Claims and
numbers inside the screen count as claims too. Upright iPhone pictures from `FRAMED shots` cut off about the bottom 6% of the screen.

If they have none, or want new ones, read `guide/capture.md` before you open the app.

Then show the preview with the headlines, and wait for a yes before the final set.

## 5. Render and look

```sh
FRAMED shots preview    # a quick look at all of them, the same for every command below
FRAMED shots            # pictures, into marketing/screenshots/en-US
FRAMED panorama         # joined-up pictures, into marketing/screenshots-panorama/en-US
FRAMED banners          # header.png and search.png, for Android feature.png, into marketing/screenshots-banners/en-US
FRAMED video            # the calm one, marketing/video/video.mp4
FRAMED ad               # the ad, marketing/video/ad.mp4
FRAMED app-preview      # the App Store's own video, marketing/video/app-preview.mp4
FRAMED video 1 3 5      # only those slides, the same for FRAMED ad
FRAMED video es-ES      # in Spanish, see `guide/languages.md`, the same for FRAMED ad
```

### Look at all of it

Open every picture and check: text not cut, headline matches the screen, colours readable.
Fix and render again until it is right.
