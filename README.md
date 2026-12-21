<p align="center">
  <img src="assets/logo.png" width="128" alt="Framed logo: a black cat climbing out of a picture frame">
</p>

<h1 align="center">Framed</h1>

<p align="center">
  <strong>Store pictures, and a video that talks, from the app you already have.</strong><br>
  A free skill for Claude Code. It works on your Mac.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/price-%240-0b0b0e?style=flat-square" alt="Price: $0">
  <img src="https://img.shields.io/badge/API%20keys-0-0b0b0e?style=flat-square" alt="API keys: 0">
  <img src="https://img.shields.io/badge/pictures-iPhone%20%C2%B7%20iPhone%20Duo%20%C2%B7%20iPad%20%C2%B7%20Android-0b0b0e?style=flat-square" alt="Pictures: iPhone, iPhone Duo, iPad, Android">
  <img src="https://img.shields.io/badge/voice-6%20languages-0b0b0e?style=flat-square" alt="Voice: 6 languages">
</p>

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/hero.png">
    <img src="assets/hero.webp" width="880" alt="Plain screenshots in, App Store pictures out. Five plain app screenshots are dragged into a frame and spin around the Framed cat until it says 100%. Then five finished pictures jump out, each with a headline above a phone.">
  </picture>
</p>

<p align="center">
  <strong>10 pictures in 9 seconds &middot; a video that talks in 27</strong><br>
  <strong>0 API keys &middot; $0</strong><br>
  <sub>Measured on a MacBook Pro with an M1 Max. <a href="#numbers">Details</a>.</sub>
</p>

You built the app. Now the store wants ten pictures, and you would rather fix bugs.

Framed opens your app, takes the screenshots, writes one short line for each, and turns them into store pictures. Then it makes a short video that says them out loud.

It is not allowed to make things up. Every line has to be true in your code or your store text. No invented numbers, no ratings you don't have.

> [!NOTE]
> **The baby app on this page belongs to the creator of Framed and is shown only for demo purposes. Your app goes there.** Framed uses your own screens, your colours, your icon and your app's name. Claude writes the headlines, the opening question and what the voice says, from what your app really does. You read it all first and say yes, or change it.

## A set that sells, in five steps

<p align="center">
  <img src="assets/viral.webp" width="880" alt="Ten store pictures for a heart rate training app, in two rows of five. One silky green and blue band flows through all of them. The first shows two phones, the headline The Zone 2 coach for rides and runs, and two small labels. On the others a part of the screen comes out of the phone: the live chart, an answer from the coach, the Lock Screen card, the week plan."><br>
  <sub>Real screens from Zone 2 Base, another app by the creator of Framed. Yours show your app, in your colours.</sub>
</p>

Type `/framed:viral` in your app's folder. It makes 5 to 10 pictures, in this order:

| | What it shows | Who knows it |
|---|---|---|
| 1. Background | one band in your brand colour, through every picture | Framed, from your app |
| 2. First picture | your app in one sentence, and proof | Framed writes the sentence, you give the proof |
| 3. Second picture | the main function | Framed, from your app |
| 4. Third picture | the feature people share | Framed suggests one, you decide |
| 5. The rest | what other apps don't have | Framed suggests some, you decide |

Proof is a real rating, a real number or an award. Have none yet? Then it uses a fact it can check in your app, like "Works offline". It never makes one up.

You see everything in one picture first and say yes, or change it. The store pictures you already have stay as they are. Want a certain number? `/framed:viral 10 pictures`.

## Hear it

There are three kinds of video. Click one to play it with sound.

<p align="center">
  <a href="assets/video.mp4"><picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/video.png">
    <img src="assets/video.webp" width="260" alt="The calm video. The headline lights up word by word above a phone that stands still and shows the app. It ends on the app's icon, name and store."></picture></a>
  &nbsp;&nbsp;
  <a href="assets/ad.mp4"><picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/ad.png">
    <img src="assets/ad.webp" width="260" alt="The ad. It opens with a question in big letters. Then the words jump in as they are spoken, the phone swings in, and the part of the screen they are about pops out of it, larger. It ends on the app's icon and name above three phones."></picture></a>
  &nbsp;&nbsp;
  <a href="assets/app-preview.mp4"><picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/app-preview.png">
    <img src="assets/app-preview.webp" width="260" alt="The App Store preview. Each screen of the app fills the picture, its line sits on it in a small label, and one screen dissolves into the next."></picture></a>
</p>
<p align="center"><sub>Demo videos only. They show the creator's own app. Yours show your app, your icon and your lines.</sub></p>

| | Calm | Ad | App Store preview |
|---|---|---|---|
| In Claude Code | `/framed:video` | `/framed:ad` | `/framed:app-preview` |
| Starts with | your first screen | a question your user would nod at | your first screen |
| The words | light up as they are read | jump in as they are read | light up as they are read |
| The phone | stands still | swings in, and the part that matters pops out | none: the screen fills the picture |
| Good for | your website, or to show what the app does | TikTok, Reels and other places where people scroll | the App Store page itself |

All three are made from the same four plain screenshots of the demo app, with the commands in this repo. You can add a few words, for example `/framed:ad it is for tired parents`.

### Your launch video

Shipping the app, or a big update? The ad is your launch video. It is vertical, so it fits TikTok, Reels and Shorts, and it ends on your icon and where to get the app. The words stay clear of the name, caption and buttons those apps draw over a video.

Every video comes with two more files, next to it:

- **A cover.** The first frame is made to be the cover: in the ad it is the opening question. It is also saved as a picture, for the apps that ask you to upload one.
- **`post.txt`.** A few short lines to paste under the video, written from the same true headlines. Framed never posts it. You do.

### Music, sounds and mood

Both videos have music and sound effects. Framed makes them itself, on your Mac, from nothing. No download, and nobody can claim them, so you can post them anywhere.

Say the mood, for example `/framed:ad bold`:

| Mood | Music | The ad moves | Used by default for |
|---|---|---|---|
| Calm | slow and soft, no beat | gently | the calm video |
| Playful | plucked notes, a light beat | the words bounce in | the ad |
| Bold | faster, kick and claps | hard and fast | |

| Sound | When |
|---|---|
| Whoosh | a screen comes in |
| Pop | a part of the screen jumps out |
| End | the icon lands on the last card: a chime, or a hit when it is bold |

Turn any of them off: `/framed:ad without the whoosh`, or `without sounds`. Don't want the music? Say `no music`. Have your own track? Give Framed the file, as long as you have the rights to it. Under a voice the music stays low.

### The App Store's own video

The App Store page can play a video before your pictures, an App Preview. Apple is strict about it, so `/framed:app-preview` makes it differently from the ad:

- Only your app: each screen fills the picture, with its line in a small label on it. No phone or colour band around it, because Apple turns that down, and no end card.
- 886 × 1920, the size Apple takes for every iPhone, 15 to 30 seconds, with a soft dissolve between screens.
- The file is the way Apple wants it: H.264, 30 frames a second, stereo sound.

Apple asks for "screen captures of the app". Framed uses your screenshots and moves them slowly, which App Review usually accepts. A recording of the app in use is safer, and Framed can't make one yet. Google Play has no video of its own: it plays a YouTube link, so use the ad there.

### With or without a voice

The first time, Claude asks which one you want:

| | No voice | With a voice |
|---|---|---|
| To install | nothing | 1.3 GB, once. Claude does it for you |
| You get | music, and the words light up | a voice reads them over the music, and the words light up |
| Languages | any that is written from left to right | English, Spanish, French, Italian, Portuguese (as in Brazil) and Hindi |

You can also say it right away: `/framed:ad without a voice`. The voice is [Kokoro](https://github.com/hexgrad/kokoro). It is free and it runs on your own Mac.

### Pick a voice

A woman reads your lines, unless you say something else:

```
/framed:ad with a man's voice
```

| | Woman | Man |
|---|---|---|
| English, American | Heart | Michael, Fenrir, Puck |
| English, British | Emma | George |
| Spanish | Dora | Alex |
| French | Siwis | |
| Italian | Sara | Nicola |
| Portuguese (Brazil) | Dora | Alex |
| Hindi | Alpha | Omega |

Not sure? Say "let me hear the voices". It reads one of your own lines in each of them, and you pick. A new voice is a 0.5 MB download, and it asks first.

When the video is done, your Mac listens to it, writes down what it hears, and shows you where that is not what you wrote.

## Numbers

<p align="center">
  <img src="assets/numbers.png" width="880" alt="Store pictures in seconds, on a MacBook Pro with an M1 Max. 10 pictures for iPhone: 9 seconds. 10 joined-up pictures for iPhone: 9 seconds. 30 pictures for iPhone, iPad and Android: 31 seconds. 1 calm video with a voice, 16 seconds long: 27 seconds. 1 ad with a voice, 19 seconds long: 33 seconds.">
</p>

That is the drawing, the middle of three runs. Your agent also has to read the app, take the screenshots and write the lines, and then it waits for your yes.

<p align="center">
  <img src="assets/voice.png" width="880" alt="It checks its own voice. 40 headlines from five real apps: the voice read them, the Mac wrote down what it heard. 99% of the words came back right, 221 of 224. The other three: calm came back as comp, and as in, nights as Knights. 37 lines had every word right, 3 lines had one word off.">
</p>

Lines like those three are what it shows you at the end of a video. You listen, and you decide.

## How it works

<p align="center">
  <img src="assets/how.png" width="880" alt="Five steps. You have the last word. Looks: reads your app, so every word is true. Captures: takes the screenshots, or uses yours. Writes: one short line each, you say yes or no. Frames: iPhone, iPad and Android, in your colours. Speaks: a free voice reads the lines in a video. It never uploads or posts anything. You do that.">
</p>

## Where the screenshots come from

**Straight from your app.** Open your agent in the app's project folder. It builds the app, starts it in the Simulator or the Android emulator, goes to the screens you want and saves each one, with a clean status bar at 9:41. Want certain screens? Name them. If you don't, it suggests a few and asks. If your agent can't tap in the Simulator, you open the screen and it saves it. Changed the design? Ask again and you get new pictures.

**From a folder you already have.** Open your agent in the folder where your screenshots are. No code needed. It copies them and leaves yours alone. It can't read the app there, so it asks you what the app does.

Use plain screenshots, as PNG files: only the app's screen, without a headline or a phone around it.

| | Portrait | Landscape | Takes the screenshots from |
|---|---|---|---|
| iPhone | 1320 × 2868 | 2868 × 1320 | Simulator |
| iPad | 2064 × 2752 | 2752 × 2064 | Simulator |
| iPhone Duo, open | | 2853 × 2007 | Simulator |
| Android | 1080 × 1920 | 1920 × 1080 | emulator or connected phone |

**The foldable iPhone Duo** shows your app differently when it is open, so it gets its own screenshots. From April 2027, Apple wants them for every app built with the iOS 27.1 SDK or later.

<p align="center">
  <img src="assets/duo.webp" width="640" alt="A picture for the iPhone Duo: the headline above the open phone, which shows the app across its wide inner screen.">
</p>

## One long picture

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/circles.png">
    <img src="assets/circles.webp" width="880" alt="One long picture builds itself and is then cut into six. Tilted phones and circles run from one picture into the next, the headline sits in a different place each time, and a moon grows from thin to full.">
  </picture><br>
  <sub><strong>Circles</strong></sub>
</p>

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/hills.png">
    <img src="assets/hills.webp" width="880" alt="The same six pictures in the other look. One golden hill runs under all of them, the phones stand straight, the headline is above the phone and below it in turn, and a moon sits on every cut.">
  </picture><br>
  <sub><strong>Hills</strong></sub>
</p>

<p align="center">
  <img src="assets/ribbon.webp" width="880" alt="Five pictures in the third look. One silky band in the app's colours flows through all of them on a pale background, behind large phones. Headlines are large, and on some pictures a part of the screen comes out of the phone."><br>
  <sub><strong>Ribbon</strong></sub>
</p>

`framed panorama` makes one long picture and cuts it into store pictures, so they join up when people swipe. There are three looks. Say which one you want, or ask for more than one.

`/framed:viral` uses the ribbon, and also decides [what goes on each picture](#a-set-that-sells-in-five-steps).

### Something of your own

Framed also looks in your project for something that is yours. The demo app has a moon, so the moon grows as you swipe. Yours gets something from your own app.

## The wide pictures

Since iOS 27, an App Store page can have a wide picture on top, and your app can have one in the search results. `/framed:banners` makes both.

<p align="center">
  <img src="assets/header.webp" width="880" alt="The product page header: the headline and a phone in the middle, one tilted phone on each side, circles in the background."><br>
  <sub><strong>Header</strong>, 3840 × 1646</sub>
</p>

<p align="center">
  <img src="assets/search.webp" width="560" alt="The search results picture: the same headline and phones, closer together."><br>
  <sub><strong>Search results</strong>, 3840 × 2560</sub>
</p>

The store cuts these differently on each device. The headline and the top of the middle phone are in the part Apple says is always visible.

For Android, the same command makes the **Google Play feature graphic**, 1024 × 500. Google Play doesn't publish an app without one. It shows your screens without a phone around them, because that is what Google advises.

## It stops and asks

<p align="center">
  <img src="assets/asks.png" width="880" alt="At each of these it says what it sees, and waits for you. Login: you type the password, it never asks for it. Code or Face ID: you finish it on the Simulator. Permission: you say if the app may have it. Paywall: you say how to get past, it never buys. Real people: you confirm the names are fake, or it skips the screen. Empty screen: you add sample data, or pick a better one.">
</p>

## Install

Type this in Claude Code:

```
/plugin install framed --marketplace djovanovski/framed
```

You do this once, and it works in every project. Pictures and videos work right away. Only the voice is an extra: 1.3 GB, once, and it asks first.

Already have it? Get the newest version, then start a new session:

```sh
claude plugin marketplace update framed
claude plugin update framed@framed
```

Only want it in one app? Put it inside that app's folder instead:

```sh
cd path/to/your-app
git clone https://github.com/djovanovski/framed.git .claude/skills/framed
```

Add that folder to the app's `.gitignore`, because it is a git project of its own.

### Codex, Cursor, Gemini CLI and other agents

Framed is a plain skill with Python commands, so any agent that reads skills can use it. In Codex:

```sh
codex plugin marketplace add djovanovski/framed
codex plugin add framed@framed
```

For Cursor, Gemini CLI, Copilot, opencode and the others, the `skills` installer copies it where your agent looks:

```sh
npx skills add https://github.com/djovanovski/framed --skill framed
```

Codex's sandbox stops Chrome, which draws the pictures, so say yes when Codex asks to run Framed's command outside it.

Add `-g` to have it in every project. Then ask your agent in plain words, for example "make App Store pictures for this app". The `/framed:...` commands are Claude Code's; elsewhere the one `framed` skill does all of it.

## Use it

Go to your app's folder, or to the folder with your screenshots, start Claude Code there, and say what you want.

In your app's folder:

> Run this app, take screenshots of Home and Stats, and make store pictures for iPhone and iPad. Then make a video.

In a folder with screenshots:

> Make App Store pictures from the screenshots in this folder.

Only want one thing? Type its command, and steer it with a few words:

```
/framed:ad
/framed:ad bold, it is for tired parents
/framed:ad calm, with a man's voice, in Spanish
/framed:video without the whoosh
/framed:video no music, no voice
/framed:app-preview
/framed:banners
/framed:viral
/framed:viral 10 pictures
```

In a few seconds it opens one picture with everything, so you see it before you decide. After your yes, the pictures land in `marketing/screenshots` in that same folder (the ones from `/framed:viral` in `marketing/screenshots-viral-panorama`), and the video in `marketing/video`, with the text for your post.

### What you need

| For | You need |
|---|---|
| Pictures | a Mac, Python 3.9 or newer, Google Chrome |
| Screenshots it takes itself | Xcode, or Android Studio for Android |
| A video without a voice | Apple's free command line tools. They are there if you have Xcode. |
| A video with a voice | a Mac with Apple silicon, Node 22 or newer, `ffmpeg`, `uv`, and about 1.3 GB for the voice and the video maker. It asks before it downloads anything. |
| A check of the voice | macOS 26, Xcode 26 or its command line tools, and Apple's speech model for the language. English is about 150 MB to download. |

## What it can't do yet

- **Speak every language.** No German, Japanese or Chinese voice yet. The pictures can be in any language, and so can a video without a voice, if it is written from left to right.
- **Hear every mistake.** The check compares text. A word said wrong but spelled right gets through, and a made-up app name can fool it. Listen once before you post.
- **Join up landscape or right-to-left pictures.** `framed panorama` is for portrait apps in left-to-right languages.

## What leaves your Mac

The commands keep your screenshots and headlines on it. Your agent has to look at them to do its work, so Anthropic gets them, like the rest of your project.

While it makes a video, the page loads one script from jsDelivr and may ask Google Fonts for a font. Pictures need nothing from the web. The video maker's usage reports and update checks are switched off. Framed never uploads to a store. You do that yourself.

## Without an agent

It is a few small commands, and you can run them yourself: clone this repo and use `bin/framed` (`bin/aso`, its old name, still works). Settings live in your app, in `marketing/aso.json`.

| Command | What it does |
|---|---|
| `framed snap home` | saves the Simulator's screen as `home.png` |
| `framed snap home android` | the same, from Android |
| `framed shots` | makes the store pictures |
| `framed panorama` | makes the joined-up ones, in their own folder: `circles`, `hills` or `ribbon` |
| `framed banners` | makes the App Store header and search picture, and the Google Play feature graphic |
| `framed video 1 3 5` | makes the calm video from slides 1, 3 and 5 |
| `framed video es-ES` | makes it in Spanish, from your Spanish headlines |
| `framed ad` | makes the ad, with the opening question and the zooms |
| `framed app-preview` | makes the App Store's own video, 886 × 1920 |

The video settings go in the `video` part of `marketing/aso.json`:

```json
"video": {"hook": "Lost track again?", "tone": "bold", "sounds": ["pop", "end"], "music": false}
```

`tone` is `calm`, `playful` or `bold`. `sounds` is `true`, `false`, or the ones you want of `whoosh`, `pop` and `end`. `music` is a file of yours, or `false` for none; leave it out for the music Framed makes.

The agent follows [`SKILL.md`](SKILL.md), and reads a file in [`guide/`](guide) only when it needs it. How the tool is built is in [`docs/internals.md`](docs/internals.md).

## What's in this repo

| Folder | What it holds |
|---|---|
| `SKILL.md` | what your agent reads first: the rules and the commands |
| `skills/` | the `/framed:ad`, `/framed:video`, `/framed:app-preview`, `/framed:banners` and `/framed:viral` commands |
| `guide/` | the longer parts, read only when needed: pictures, video, banners, screenshots, languages |
| `bin/framed` and `aso/` | the commands that draw the pictures, make the music and render the videos |
| `tests/` | the checks, `python3 tests/check.py` |
| `docs/` | how it is built |
| `assets/` | the pictures and videos on this page |

## Questions

**Do I need to know Python?**
No. You talk to your agent, it runs the commands.

**Will it post my app somewhere?**
No. It makes files. You look at them, and you upload them.

**Can I change a line, a colour or the voice later?**
Yes. Say it, and it makes the pictures again in seconds, and the video in a minute or two.

**How many tokens does it use?**
In our test, an ad from four screenshots filled about 70,000 tokens of Claude's context by the end. Half of that is Claude Code itself, before Framed starts. At Anthropic's API prices that was less than one dollar with Opus. On a Claude plan it counts towards your normal limits. A big project, more plugins or more changes use more. Making the pictures, the video and the voice uses no tokens, that happens on your Mac.

**Do I have to install the voice?**
No. Without it you get the same video with music, and the words light up for people to read along.

**What if Apple changes the sizes?**
Update Framed. Can't wait for that? Tell your agent: it reads the new size on Apple's page, puts it in your settings, and everything grows with it.

**Why a cat?**
Cats climb into anything that looks like a frame.

Questions or ideas, or want to show what you made? Ask in [Discussions](https://github.com/djovanovski/framed/discussions).

Found a bug, or want to help? See [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

[MIT](LICENSE). Use it for anything, also for paid apps.

## Thanks

[Kokoro](https://github.com/hexgrad/kokoro) is the voice and [HyperFrames](https://github.com/heygen-com/hyperframes) makes the video. This README owes its short sentences to [Ponytail](https://github.com/DietrichGebert/ponytail).
