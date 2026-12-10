---
name: framed
description: Make App Store and Google Play screenshots and a short voiced promo video for an iPhone, iPad or Android app, from the Simulator, an Android device or existing screenshots. Use when the user asks for App Store screenshots, store pictures, an App Store header or search results picture, a promo video, an app video with a voice, or asks for Framed. Runs on the user's own Mac with a free local voice (Kokoro); no API key needed.
---

# Framed: store pictures and a voiced video

`aso` turns raw screenshots plus one short headline each into store pictures (iPhone
1320x2868, iPad 2064x2752, iPhone Duo 2853x2007, Android 1080x1920), the two wide App Store pictures (header and search results) and a vertical video (1080x1920) that reads the headlines aloud. You write the settings,
the commands do the rendering.

Below, `ASO` means `bin/aso` in the folder that holds this file. Use its full path and run it
from the app's project folder.

## Rules

- Write only what the app really does. Check each claim in its code or store text. No invented
  numbers, ratings, awards, medical claims or competitor names. If a feature is still simulated or
  unfinished, tell the user and leave it out.
- Show the user the headlines and wait for their yes before rendering the final set.
- Ask before downloading or installing anything, and say the size.
- Never ask for App Store keys. Framed does not upload: the user does that.
- Never post or commit unless the user asks for it.
- If `marketing/aso.json` already exists, read it and change only what was asked. A new project has none yet, so list the
  folder before you read it: a failed command looks like a crash to the user.

## 1. Check the Mac

Pictures need macOS, Python 3.9 or newer and Google Chrome (`$CHROME` points at another copy).
`aso snap` needs Xcode, or Android Studio for Android. Set up the video part only if the user wants a video.
Chrome crashes inside an agent's sandbox, so if yours has one, ask to run the commands outside it.

## 2. Learn the app

Find in the project: the app's name, its icon (largest PNG in `AppIcon.appiconset`), its main
colours, and what it does. Look at the existing screenshots before writing about them.

Only a folder with screenshots, and no project? Work in that folder. Look at every picture, take the colours from
them, and ask the user for the app's name and what it does. There is no code to check a claim against, so write
only what the screens show or the user told you. If they want new screenshots taken, ask where the project is.

## 3. Write `marketing/aso.json`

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
  "video": {"hook": "Lost track again?", "slides": [1, 2, 3, 4]}
}
```

What `ASO` makes can be made again, so offer to put `marketing/screenshots*/` and `marketing/video/` into the project's
`.gitignore`. Not `marketing/raw/`: without the captures nothing can be made again.

- `devices`: any of `iphone`, `ipad`, `duo`, `android`. The same slides are drawn for each one, in its own
  size. Include only devices the app really supports. Google Play takes at most
  8 phone pictures, and wants at least 4.
- `duo` is the foldable iPhone Duo, open and lying flat. Apple asks for its pictures from April 2027 for apps built with the iOS 27.1
  SDK or later; before that they are optional, and the store page then shows a badge for it. Only from `ASO shots`: `ASO panorama` leaves it out, the video and the banners use the iPhone.
- `landscape`: `true` (inside `shots`) for an app that runs sideways. Captures and pictures are then sideways too
  (2868x1320, 2752x2064, 1920x1080); the video stays vertical and shows the phone lying down. Not for `ASO panorama`.
- `slides`: 4 to 10, in store order, strongest first. `raw` is the PNG's name without `.png`.
  `name` must keep the `NN_iphone69_word` form; `iphone69` becomes `ipad13`, `duo` or `android` by itself.
- `line1` is in the text colour and `line2` in the `grad` colours. Together they are one
  sentence, and the video reads exactly that. Up to about 20 characters each.
- `sub` is a small extra line, pictures only.
- `theme`: six-digit hex from the app itself. `fg` and both `grad` colours must be easy to read
  on `bg`.
- `art` (inside `shots`, only for `ASO panorama`): pictures from the app's own project, see section 5.
- `look` (inside `shots`, only for `ASO panorama`): `circles` (default) or `hills`, see section 5.
- `banners` (inside `shots`, only for `ASO banners`): up to three slide numbers, see section 5. Without it: the first three.
- `sizes` (inside `shots`): only when a store changed its sizes and this tool is not updated yet, for example
  `{"iphone": [1320, 2868], "ipad": [2064, 2752]}` as [width, height]. Text and phone grow or shrink with it. If the store refuses
  a picture because of its size, or the user asks, read the sizes on the store's own page and never guess them:
  https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications/
- `focus`, per slide, only for `ASO ad`: the part of the capture the headline is about, as [left, top, right, bottom],
  each from 0 to 1. It pops out of the phone, larger, while the line is read. Look at the capture and take one whole
  card, chart or group of buttons, with a little space around it and nothing cut through. Wide and low gets largest, but a whole card comes first.
  Cut it out and look before you render, for example for [0.04, 0.18, 0.96, 0.42]:
  `ffmpeg -i marketing/raw/home.png -vf "crop=iw*(0.96-0.04):ih*(0.42-0.18):iw*0.04:ih*0.18" -frames:v 1 -y "$TMPDIR/focus.png"`.
- `video.hook`, only for `ASO ad`: the opening line, read aloud over big letters before the first slide. See "An ad that sells" in section 5.
  It is for the base language; for more, write `{"en-US": "...", "es-ES": "..."}`.
- `video.name` and `video.icon` (path to the icon PNG, from the project folder) add an end card that says "On the App
  Store". Leave both out if the app is not live there. Without the icon the app's name is never said or shown, so if you
  cannot find it, ask the user for it.
  The video shows the first phone in `devices`; if that is `android`, the card says "On Google Play".
- `video.music`: optional quiet audio file the user has the rights to, at least as long as the video.
- `video.voice`: who speaks, see "Choose the voice" in section 5. One name for the base language, e.g. `am_michael`, or one per
  language: `{"en-US": "am_michael", "es-ES": "em_alex"}`. Without it a woman speaks.

## 4. Get the screenshots

If the user has plain screenshots, copy the PNGs into `marketing/raw/` and leave the originals where they are. Plain means the app's
screen only: no headline, phone frame or mock-up. iPad screenshots go in `marketing/raw/ipad/`, iPhone Duo ones (open, 2853x2007) in `marketing/raw/duo/` and
Android ones in `marketing/raw/android/`, with the same file names.

If they have none, take them yourself:

1. Run the app in the Simulator: use a build that is already installed, or build the project.
2. Get past the start of the app. See "Stop and ask" below.
3. Use the screens the user named, for example "use Home and Stats". If they named none, look
   through the app, suggest 4 to 6 with one reason each, and ask which to use.
4. Open each screen with your Simulator tool, or ask the user to open it. Only look around:
   do not create, edit, send, call, buy or delete anything.
5. Save each one, when the app is past its start screen and done loading. Then open the PNG and check that it shows the right screen:

```sh
ASO snap home        # saves marketing/raw/home.png with a clean 9:41 status bar
ASO snap de-DE/home  # the same screen in another language, into marketing/raw/de-DE/
ASO snap home android   # from the running emulator or connected phone, into marketing/raw/android/
```

Pick screens with realistic sample data: no empty lists, login pages, debug text or real
people's or customers' details. If you are not sure the data is fake, ask before using it. Claims
and numbers inside the screen count as claims too. An iPad Simulator saves
into `marketing/raw/ipad/` once `ipad` is in `devices`, and is refused before that. Use one modern device of each kind
for every screen (a 13-inch iPad). An iPhone Duo Simulator saves into `marketing/raw/duo/` once `duo` is in `devices`. Open it
flat first, with your Simulator tool or by asking the user: folded, the picture would be black, so the command refuses it. The app
looks different there, so check that nothing is cut off or empty. Every device is held the way the app runs: for `landscape`, turn the Simulator first. If several
Simulators run, the command lists them, so add the id. Upright iPhone pictures from `ASO shots` cut off about the bottom
6% of the screen, so keep nothing important there.

### Stop and ask

At each of these, stop, say what you see, and wait for the user's answer:

| You see | Ask the user to |
|---|---|
| Login or sign-up | Log in themselves with a demo account. First look in the code for a demo mode or sample data and offer that. Never type, read or ask for a password |
| A code by SMS or email, Face ID, a CAPTCHA | Finish it themselves in the Simulator |
| A permission request (location, contacts, notifications, tracking) | Say whether to allow it |
| A paywall or purchase | Say how to get past it, for example a StoreKit test file. Never buy |
| Real people, colleagues or customers, or you cannot tell | Confirm the data is fake, or switch account. First try a view without names, such as another grouping |
| Empty or junk data ("test", "asdf", old dates) | Add good sample data, or pick other screens |

For "Save Password?" choose "Not Now". After a login, check the first screen before saving
anything: a login that works does not mean the data is safe to show.

Before rendering, show the user the chosen screens with their headlines, and wait for a yes.

## 5. Render and look

```sh
ASO shots            # pictures, into marketing/screenshots/en-US
ASO panorama         # joined-up pictures, into marketing/screenshots-panorama/en-US
ASO banners          # header.png and search.png, into marketing/screenshots-banners/en-US
ASO video            # the calm one, marketing/video/video.mp4
ASO ad               # the ad, marketing/video/ad.mp4
ASO video 1 3 5      # only those slides, the same for ASO ad
ASO video es-ES      # in Spanish, see section 6, the same for ASO ad
```

### Plain or joined-up

`ASO shots` puts every headline at the top centre (with `landscape`: left of the phone, above the iPad). `ASO panorama`
makes one long picture cut into slides. Ask which one the user wants, or make both; they go to different folders. It has two looks, `shots.look`:

- `circles`: tilted phones, circles and art run across the cuts, and the headline moves around (top left, at the bottom
  in a circle, top centre). Lively, and closer to the app's own background.
- `hills`: one hill in the first `grad` colour runs under all pictures, phones stand straight, the headline is above and
  below in turn, and art sits on every cut. Bolder, and every screen is easy to read. Both looks in one go? Render one, change `look` and `out`, render the other.

For both:

- Order of the pictures: the first one sells the app, so start with what makes it different, in a bright, full screen.
  Never open with a problem, a dark screen or an empty one.
- With `circles`, slides 2, 5 and 8 hold the headline in a small circle, so give them the shortest ones.
- Art makes it look like this app and no other. Look in the project for something people know from the app:
  a moon, a coin, a character, an object from the game. Try the asset catalog, the app icon's layers,
  drawings in code (a SwiftUI `Shape` or `Canvas` can be copied to SVG with the same colours). Use only art
  that belongs to the app, with a transparent background. Copy it to `marketing/art/` and list it:
  `"art": ["marketing/art/moon-1.svg", "marketing/art/moon-2.svg"]`. With `circles` one or two pieces sit on every three
  slides, with `hills` one on every cut, in turn, so a series can change from slide to slide, for example a moon that grows. No good art? Leave it out.
- `theme.shapes`: two hex colours for the circles. Without it they come from the theme.
- Not for `landscape` apps or right-to-left languages.

### Header and search picture

Since iOS 27 an App Store page can have a wide header on top (3840x1646), and the app a wide picture in search results (3840x2560).
`ASO banners` makes both: the headline and a phone in the middle, two more phones beside them. `ASO banners 2 1 4` picks the
slides: the first one gives the headline and the phone next to it, the other two stand at the sides.

- One clear idea for someone who never heard of the app. In search it has to say at a glance what the app does, so take the
  headline that does that, even if it is not the first slide.
- Apple does not want prices, discounts, web addresses, awards you cannot prove or other platforms in them.
- The store cuts the sides and the top off on some devices. Only the safe area is always whole, so look at that alone too:
  `ffmpeg -i header.png -vf "crop=1646:661:1097:493" -y "$TMPDIR/safe.png"`, and for `search.png` `crop=2168:1030:836:765`.
- They are optional, and only for the App Store. The user uploads them in App Store Connect, under Product Page Information, in the
  tabs Header and Search Results, and can see there how each device cuts them. They can be sent in without a new version of the app.

### Calm video or ad

`ASO video` is calm: the headlines light up word by word above a phone that stands still. `ASO ad` is made to stop someone who
scrolls: an opening question, words that jump in, and the part that matters pops out of the phone. Ask which one the user
wants, or make both; they are different files. If they only say "a video", make the calm one and offer the ad.

### Choose the voice

| | Woman | Man |
|---|---|---|
| English, American | `af_heart` (what you get without asking) | `am_michael`, `am_fenrir`, `am_puck` |
| English, British | `bf_emma` | `bm_george` |
| Spanish | `ef_dora` | `em_alex` |
| French | `ff_siwis` | none |
| Italian | `if_sara` | `im_nicola` |
| Portuguese (Brazil) | `pf_dora` | `pm_alex` |
| Hindi | `hf_alpha` | `hm_omega` |

If the user names a voice or says "a man's voice", set `video.voice` and go on (a man in English: `am_michael`). When you show the lines,
say in one sentence which voice it will be and that they can have another one or hear samples. Do not make them choose.

Each voice is a file of 0.5 MB that is downloaded once. Ask before that. If they want to hear samples, take one or two of their own
lines, name the voices and the size, and after their yes:

```sh
cd ~/.aso-voice && export HF_HOME=$PWD/hf HF_HUB_CACHE=$PWD/hf/hub
for v in am_michael am_fenrir am_puck bm_george; do
  venv/bin/python -c "import sys; from huggingface_hub import hf_hub_download as d
d('hexgrad/Kokoro-82M', 'voices/%s.pt' % sys.argv[1], revision=open('hf/hub/models--hexgrad--Kokoro-82M/refs/main').read())" $v
  mkdir -p "$TMPDIR/voices/$v"
  echo '["One of their lines."]' | HF_HUB_OFFLINE=1 venv/bin/python REPO/aso/voice.py "$TMPDIR/voices/$v" $v
done      # 0.wav in each folder is the first line
```

`REPO` is explained in "Set up video". Give the user the files under the names of the voices, or play them one by one with `afplay`, saying which is which.

### An ad that sells

People decide in the first two seconds, so build it like an ad and not like a tour:

- `hook`: the moment in which someone needs this app, in their own words, as a question of at most 7 words. "Who paid last
  time?", not "Discover our new app". Write a new one, do not reuse this example. It may not promise anything the app does not do.
- The first slide answers the hook, also when that is a dark screen. Then one thing per slide, the strongest first. Three or four slides are enough.
- Headlines say what the user gets ("Know who paid what"), not what the app has ("Expense list").
- Give every slide a `focus`, so the part that proves the line is large enough to read on a phone.
- The end card (`name` and `icon`) says where to get it.

Show the hook and the parts you picked together with the headlines, before the user's yes.

### Look at all of it

Open every picture and check: text not cut, headline matches the screen, colours readable.
For the ad, check that every `focus` shows a whole part of the screen. For each video you made, look at
`ffmpeg -i marketing/video/video.mp4 -vf "fps=2,scale=200:-1,tile=10x5" -frames:v 1 -y "$TMPDIR/check.png"` (the ad is `ad.mp4`). You cannot hear it, but macOS 26 can: at the end
the command prints `CHECK THE VOICE` for each line that it heard differently, or says why the voice was not checked. Tell the
user which lines, as a question and not as an error: it only compares text. Some are fine ("nights" heard as "Knights", "why" as "Y", a
made-up app name), and a word said wrongly but spelled the same gets through. So always ask the user to listen.
Fix and render again until it is right.

## 6. Other languages

Set `shots.headlines` to a folder such as `marketing/headlines` and write one file per locale,
`en-US.json` included: `[{"id": "<slide name>", "line1": "", "line2": "", "sub": ""}]`. Put that
language's screenshots in `marketing/raw/<locale>/` (iPad: `marketing/raw/ipad/<locale>/`). List right-to-left locales in `shots.rtl`.
Then run `ASO shots en-US de-DE`.

`ASO video es-ES` makes `video-es-ES.mp4` from the same files. The voice speaks English, Spanish (one reading for
Spain and Latin America), French, Italian, Portuguese (as in Brazil) and Hindi. Suggest that a native speaker listens to it.
The first time, the command names a voice file to download (about 0.5 MB), and macOS may need its own speech model to check
that language (the English one is about 150 MB to download and 400 MB on disk, the others were not measured). Ask the user
before both.

## 7. Upload

Framed does not upload: the user does it by hand, and you tell them how. App Store Connect asks for the medium
iPhone size (6.1"/6.3"), and these pictures are for the large one (6.9"). Make copies for the medium slot, and put the originals in the 6.9" slot:

```sh
mkdir -p medium && sips -z 2622 1206 *_iphone69_*.png --out medium     # with `landscape`: -z 1206 2622
```

iPad and Android files go up as they are.

## Set up video

Already done if `sh -c 'ls -d ~/.aso-voice/venv/bin/python ~/.aso-voice/node_modules/.bin/hyperframes ~/.aso-voice/hf/hub/*/snapshots/*/voices/af_heart.pt ~/.cache/hyperframes/chrome/chrome-headless-shell/* 2>/dev/null; true'`
finds all four. Once per Mac, about 1.3 GB, Apple silicon only. Needs Node 22+, `ffmpeg` and `uv` (`brew install node ffmpeg uv`).
`REPO` is the real path of the folder that holds this file: what `cd <that folder> && pwd -P` prints.

```sh
mkdir -p ~/.aso-voice && cd ~/.aso-voice
uv venv --python 3.12 venv
uv pip install --python venv/bin/python -r REPO/voice-requirements.txt
HF_HUB_CACHE=$PWD/hf/hub venv/bin/python -c "from huggingface_hub import hf_hub_download as d
for f in ('config.json','kokoro-v1_0.pth','voices/af_heart.pt'): d('hexgrad/Kokoro-82M', f)"
npm install --prefix . hyperframes@0.9.107
export HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_NO_UPDATE_CHECK=1     # no usage report, no look for updates
node_modules/.bin/hyperframes browser ensure    # its own copy of Chrome
```

## Install this skill

In Claude Code: `/plugin install framed --marketplace djovanovski/framed`. Or clone the repo and link it:

```sh
mkdir -p ~/.claude/skills
ln -sfn REPO ~/.claude/skills/framed
```
