# How Framed is built

Framed is the name, `framed` the skill, and `aso` the command. It makes App Store
and Google Play pictures and a voiced video. Nothing here talks to a store.

The code lives here, the data lives in each app's project, in `marketing/aso.json`. There is nothing
to install for the pictures: one clone, on a fixed path, used by every app.

```sh
export PATH="$HOME/framed/bin:$PATH"
```

## Layout

```
.claude-plugin/         what `/plugin install` reads
SKILL.md                the short guide an agent follows, with the main settings
guide/                  the rest of it, one file per job, read only when needed
skills/*/SKILL.md       `/framed:video`, `/framed:ad` and `/framed:banners`, one thing and nothing else; they send the agent to the guide above
bin/framed                 the commands
aso/config.py           finds and loads the app's marketing/aso.json
aso/rawstore.py         where the raw captures are, per device and language
aso/snap.py             Simulator or Android screen -> raw capture
aso/shots.py            store pictures for iPhone, iPad and Android, upright or sideways
aso/panorama.py         the same slides as one long picture that runs across the cuts
aso/ribbon.py           its third look: the flowing band, large phones, enlarged parts and labels
aso/chrome.py           HTML page -> PNG, with headless Chrome
aso/preview.py          `aso ... preview`: everything in one small picture, before the user says yes
aso/video.py            headlines, captures and colours -> voiced mp4
aso/sound.py            music and sound effects for each tone, made from sine waves and noise, so nothing to license
aso/voice.py            Kokoro speech and the time of each word; runs in its own Python 3.12
aso/film.swift          the video without a voice: WebKit draws the same page, AVFoundation saves it; `--sheet` shows its frames
aso/ear.swift           lets macOS write down what it hears in the finished voice
voice-requirements.txt  the Python packages of the voice, with fixed versions
assets/                 pictures of the README; their sources are in assets/src
tests/check.py          see "Checks"
```

## Commands

```sh
framed config                     # aso.json as written, and where it and the app are
framed raw [locales]              # where the raw captures are, and which ones are missing
framed snap home                  # save the Simulator's screen as home.png in the raw folder
framed snap de-DE/home            # the same screen in another language
framed snap home android          # from the running emulator or the connected phone
framed shots [locales]            # store pictures, for every device in shots.devices
framed panorama [locales]         # the joined-up ones, into <shots.out>-panorama
framed banners [locale] [slides]  # header.png and search.png for the App Store, feature.png for Google Play, into <shots.out>-banners
framed video [locale] [slides]    # the calm video of those slides; without any: video.slides, or the first four
framed ad [locale] [slides]       # the ad, from the same slides plus video.hook and the focus of each slide
```

The settings are in `marketing/aso.json`, in the current folder or any folder above; `$ASO_CONFIG` wins.
`SKILL.md`, section 3, has a complete example. Settings that are only for special cases:

| Key | What it does |
|---|---|
| `shots.canvas`, `type`, `phone` | sizes of the upright iPhone picture. iPad, Android and sideways sizes are fixed in `aso/shots.py` |
| `shots.sizes` | `{"iphone": [1320, 2868]}`, another size for one device; type and phone are scaled with it, in `for_device()` |
| `shots.rtl` | languages written from right to left |

## Joined-up pictures

Every slide is its own page that also holds its neighbours' phones, circles and art, moved by whole
picture widths, so both sides of a cut show the same thing. `place()` in `aso/panorama.py` works out how big a
phone can be: whole, so the app's tab bar shows, and clear of the headline and the circle. It is for
upright apps in left-to-right languages. `LOOKS` has two of the looks; `hills()` draws one hill as wide as all pictures together. The third, `ribbon`, is in `aso/ribbon.py`.

## The wide pictures

`aso/banners.py`. `KINDS` has the sizes and safe areas, with the pages they come from; Google gives no safe area, so that one is our own. Headline and first phone stand in the safe
area, the other two outside it. `feature` has only the screens, no phones: Google advises against devices in it.

## iPhone Duo

`DEVICES["duo"]` in `aso/shots.py` is the open foldable, always wider than high. `simctl io screenshot` saves its inner screen also when
it is folded, black and higher than wide, so `framed snap` looks at the size before it replaces a capture. The small outer screen
(1398x2034) is not drawn.

## When a store changes its sizes

The sizes are in `DEVICES` and `LANDSCAPE` in `aso/shots.py` and in `KINDS` in `aso/banners.py`. Until those are changed, an app can set
`shots.sizes` itself. A new kind of device needs its own line in `DEVICES` and `LANDSCAPE`, and a look at the pictures.

## Video

`framed video` reads each slide's headline aloud over its raw capture and writes a 1080x1920 mp4 in the app's
own colours. For a sideways app it stays vertical, with the phone lying down.
`compose()` writes the page, with the scenes of `calm_scenes()` for `framed video` or `ad_scenes()` for `framed ad`. `popped()` works out where the part
in `focus` sits on the phone, and how large it can get.
Everything runs on the Mac: Kokoro speaks, HyperFrames renders, ffmpeg sets the loudness. Without the voice, `aso/film.swift` makes
the video alone. The page loads GSAP
from jsDelivr, so rendering needs the internet.

Kokoro gives the time of each word only for English. For Spanish, French, Italian, Portuguese and Hindi,
`shared()` in `aso/voice.py` works them out from how long each sound lasts.

At the end `aso/ear.swift` lets macOS 26 write down what it hears, and lines that differ are printed as
`CHECK THE VOICE`. It compares text, so a word said wrongly but spelled the same gets through.

The voice and HyperFrames live outside this repository, in `~/.aso-voice` (`$ASO_VOICE_HOME` moves it), with
HyperFrames' own Chrome in `~/.cache/hyperframes`: about 1.3 GB together. `$HYPERFRAMES` points at another copy.

Licences: Kokoro and HyperFrames are Apache 2.0. Kokoro's `phonemizer-fork` and espeak-ng are GPLv3; the
user installs them, they are not shipped here.

## Raw captures

In this order: `$RAW`, then `shots.raw` in the app's settings, then `marketing/raw`. iPhone captures sit in the folder itself, the others in `ipad/` and `android/`, other languages in
`<locale>/` below that. Never keep them in `/tmp`: macOS clears it, and without the captures no picture can be made again.

## Checks

```sh
python3 tests/check.py      # video, voice, captures, devices, joined-up pictures; needs no Chrome and no voice
```

## Code and data

Data stays in the app: ids, languages, headlines, the slide list, the **theme** (background, gradient, text
colours) and the devices. Code lives here: the pages, the Chrome step, the video.

The line that matters: **the HTML template is code, the values it puts in are data.** Colours baked into a template
are how one tool turns into a different copy for every app.

Not here: uploads, prices, and scripts that drive one particular app to its screens.

## Python

Python is macOS' own 3.9, `/usr/bin/python3`, without packages. Keep it that way: no app needs an install step.
Only the voice has its own Python.
