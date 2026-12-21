# The video and the ad

## With or without a voice

A video works right away, with nothing to install: without a voice, the words light up at reading speed, in any language that is written from left
to right. The voice is an extra, once about 1.3 GB, for English, Spanish, French, Italian, Portuguese and Hindi.

The voice is there if `sh -c 'ls -d ~/.aso-voice/venv/bin/python ~/.aso-voice/node_modules/.bin/hyperframes ~/.aso-voice/hf/hub/*/snapshots/*/voices/af_heart.pt ~/.cache/hyperframes/chrome/chrome-headless-shell/* 2>/dev/null; true'`
finds all four. If not, let the user choose, once, together with the lines. Use your question tool (AskUserQuestion) if you have it, otherwise
ask in text. Skip it if they already said with or without a voice. First check `which node ffmpeg uv; true`, and name the missing ones in the
option with a voice, because they are installed too.

| The app's language | Ask "Do you want a voice in the video?" with |
|---|---|
| has a voice | "No voice": ready now, nothing to install, the words light up. "With a voice": I install it for you, 1.3 GB, once |
| has none (see `voice.md`) | "In <their language>, no voice": ready now, nothing to install. "In English, with a voice": I install it for you, 1.3 GB, once |

"With a voice" is their yes to the download. Then read `setup-video.md` in this folder, install it all yourself and go on with the video. If the install fails, say so and offer the video without a voice.

- `FRAMED` leaves the voice out by itself when it is not installed or does not speak the language. `"voice": false` in `video` always leaves it out.
- No voice for the app's language (see `voice.md`)? Do not switch to English unless they choose that.
- Every video has music and sounds made on the Mac, so it is never silent. See "Tone, music and sounds".

## Calm video or ad

`FRAMED video` is calm: the headlines light up word by word above a phone that stands still. `FRAMED ad` is made to stop someone who
scrolls: an opening question, words that jump in, and the part that matters pops out of the phone. Ask which one the user
wants, or make both; they are different files. If they only say "a video", make the calm one and offer the ad.

## Settings

- `focus`, per slide, only for `FRAMED ad`: the part of the capture the headline is about, as [left, top, right, bottom],
  each from 0 to 1. It pops out of the phone, larger, while the line is read. Look at the capture and take one whole
  card, chart or group of buttons, with a little space around it and nothing cut through. Wide and low gets largest, but a whole card comes first.
  `FRAMED ad preview` shows every part as it will pop out. Use that to check them, not a crop of your own.
- `video.hook`, only for `FRAMED ad`: the opening line, read aloud over big letters before the first slide. See "An ad that sells" below.
  It is for the base language; for more, write `{"en-US": "...", "es-ES": "..."}`.
- `video.name` and `video.icon` (path to the icon PNG, from the project folder) add an end card that says "On the App
  Store". Leave both out if the app is not live there. Without the icon the app's name is never said or shown, so if you
  cannot find it, ask the user for it.
  The video shows the first phone in `devices`; if that is `android`, the card says "On Google Play". In a language
  without a voice it says only "App Store" or "Google Play".
- `video.music`: music made on the Mac for the tone, unless the user gives a file they have the rights to (at least as long as the video), or says no music (`false`).
- `video.sounds`: `false` for no sound effects, or only the ones the user wants: `["whoosh", "pop", "end"]`, the whoosh when a screen comes in, the pop when a part jumps out, the sound on the end card. "No whoosh" is `["pop", "end"]`.
- `video.tone`: `calm`, `playful` or `bold`. See "Tone, music and sounds".
- `video.voice`: who speaks. One name for the base language, e.g. `am_michael`, or one per
  language: `{"en-US": "am_michael", "es-ES": "em_alex"}`. Without it a woman speaks.

If the user names a voice or says "a man's voice", set `video.voice` and go on (a man in English: `am_michael`). When you show the lines,
say in one sentence which voice it will be (or that there is none) and that they can have another one or hear samples. Do not make them choose.
Any other voice, samples or a language: read `voice.md` in this folder first.

## The App Store's own video

`FRAMED app-preview` makes an App Preview, the video on the App Store page. Apple's rules make it different from the ad:

- Only what is in the app: each screen fills the whole picture, with its line on it in a small label. No phone, no band of colour (Apple turns down framing), no circles, no opening question, no end card.
  Apple allows text and a voice over it, and music. Leave prices out of the lines.
- 886x1920 (1920x886 for a sideways app), the size for every iPhone. 15 to 30 seconds: shorter, and each screen stays longer; longer, and it
  stops and asks for fewer slides. 3 to 6 slides is about right.
- A dissolve between the screens, so nothing looks like a feature the app does not have.
- Calm by default, and no whoosh.
- Apple wants "video screen captures of the app". These are still screenshots that slowly move, which App Review usually accepts, but
  say so to the user: a recording of the app in use is safer, and Framed does not make one yet.
- Google Play has no video of its own: it shows a YouTube link. For Android, make the ad or the calm video and put that on YouTube.

## Tone, music and sounds

The tone sets the music, the sounds and, in the ad, how the words and phones move. Framed makes the music and the sounds itself,
from nothing, on the Mac, so they are free to post anywhere.

| Tone | Music | Moves (ad) | Good for |
|---|---|---|---|
| `calm` | slow and soft, no beat | gently | the calm video (its default), apps for sleep, health, focus |
| `playful` | plucked notes and a light beat | words bounce in | the ad (its default), apps for families, games, habits |
| `bold` | faster, kick and claps | hard and fast | a launch, sport, money, apps that save time |

Pick the one that fits the app, say it in a few words when you show the lines, and change it if the user says a mood ("more energy",
"calmer"). Write the lines in that mood too: calm is quiet and kind, bold is short and sure. Under a voice the music stays low.

## An ad that sells

People decide in the first two seconds, so build it like an ad and not like a tour:

- `hook`: the moment in which someone needs this app, in their own words, as a question of at most 7 words. "Who paid last
  time?", not "Discover our new app". Write a new one, do not reuse this example. It may not promise anything the app does not do.
- The first slide answers the hook, also when that is a dark screen. Then one thing per slide, the strongest first. Three or four slides are enough.
- Headlines say what the user gets ("Know who paid what"), not what the app has ("Expense list").
- Give every slide a `focus`, so the part that proves the line is large enough to read on a phone.
- The end card (`name` and `icon`) says where to get it.
- TikTok, Reels and Shorts draw their own name, caption and buttons over the video. `FRAMED` keeps the headlines and the parts that pop out
  clear of them, so do not move them back to the edges.

Run `FRAMED ad preview` before the user's yes: they see every scene, and you write the hook and the headlines below it.

## Look and listen

For the ad, check that every `focus` shows a whole part of the screen. For each video you made, look at
`swift -suppress-warnings REPO/aso/film.swift --sheet marketing/video/video.mp4 "$TMPDIR/check.png"`, two pictures for each second (the ad is `ad.mp4`, `REPO` is the folder that holds `SKILL.md`).

With a voice: you cannot hear it, but macOS 26 can. At the end
the command prints `CHECK THE VOICE` for each line that it heard differently, or says why the voice was not checked. Tell the
user which lines, as a question and not as an error: it only compares text. Some are fine ("nights" heard as "Knights", "why" as "Y", a
made-up app name), and a word said wrongly but spelled the same gets through. So always ask the user to listen.

## Share it

The ad is also the launch video: for the day the app comes out, a new version, or a post about it. When a video is done, write
`marketing/video/post.txt` next to it, ready to paste under the video on TikTok, Reels, X or LinkedIn:

- One opening line, the `hook` or close to it. Then two or three short lines with what the user gets, from the headlines. Then where to get it:
  the app's name and the store.
- Only what the video and the app already say. No hashtag walls, at most three. No emoji unless the user asks.
- Show it to the user with the video. Never post it: they do that.
