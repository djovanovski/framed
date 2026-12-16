---
name: banners
description: Make only the wide store pictures for an app, the App Store header and search results picture and the Google Play banner (feature graphic).
argument-hint: "[the headline, which screens, or a language]"
disable-model-invocation: true
---

# Only the wide pictures

Make the wide pictures, `FRAMED banners`, and no store pictures and no video. The user said: $ARGUMENTS (if that is not filled in, go by their own words)

`ROOT` is `${CLAUDE_PLUGIN_ROOT}`, or, if your agent left that as it is, the folder two above this file.
Read these two first, together, with your Read tool: `ROOT/SKILL.md` (the rules, the settings and the commands; all of its
rules count here too) and `ROOT/guide/banners.md`. Any other file in `guide/` only if you need it,
and `FRAMED` is `ROOT/bin/framed`. Then:

1. See what is there with exactly this, nothing added: `ls -a . marketing marketing/raw 2>/dev/null; true`. Read `marketing/aso.json` only if it is listed.
2. Use the `marketing/aso.json`, captures and headlines that are there. Make only what is missing (sections 2 to 4). You may
   write the settings as a draft before the user's yes.
3. `shots.devices` decides which ones: "iphone" or "ipad" gives the App Store header and search picture, "android" the Google Play feature
   graphic. Set it to what the app and the user's words say.
4. Choose the headline and up to three screens.
5. Run `FRAMED banners preview` and look at it. When it is right, `open` it on the user's screen, tell them so, and wait for their yes. One yes is enough.
6. Run `FRAMED banners`, look at every picture and at the safe areas, and fix what is wrong.
7. Say where they are, and where they go in App Store Connect or Play Console.
