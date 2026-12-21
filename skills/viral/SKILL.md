---
name: viral
description: Make a store picture set that sells, in five steps. One band in the app's colour flows across every picture, slot 1 says what the app is with proof, slot 2 the main function, slot 3 the feature people share, the rest what other apps lack.
argument-hint: "[your proof, the feature people love, or a language]"
disable-model-invocation: true
---

# The five-step set

Make joined-up store pictures with the `ribbon` look, `FRAMED panorama`, and no video. The user said: $ARGUMENTS (if that is not filled in, go by their own words)

`ROOT` is `${CLAUDE_PLUGIN_ROOT}`, or, if your agent left that as it is, the folder two above this file.
Read these two first, together, with your Read tool: `ROOT/SKILL.md` (the rules, the settings and the commands; all of its
rules count here too) and `ROOT/guide/pictures.md`. Any other file in `guide/` only if you need it,
and `FRAMED` is `ROOT/bin/framed`.

## The five steps

1. **Background in the brand colour.** `look` is `ribbon`: one band flows through all pictures. `theme.grad` is the app's main colour and
   one next to it, such as green and blue: opposites, such as violet and yellow, turn brown where they mix. `theme.bg` is nearly white with a hint of that colour (`#F1FAF7` for a green app), `fg` nearly black. Is the app's
   brand clearly dark? Then a very dark `bg` and a white `fg`.
2. **Slot 1: the app in one sentence, and proof.** `line1` and `line2` together say what it is and for whom ("The Zone 2 coach for / Rides & runs").
   The proof goes in `tags`. Its screen and the one of slot 2 are both shown.
3. **Slot 2: the main function.** What people open the app for, with its best screen.
4. **Slot 3: the feature people share.** The one someone would show a friend.
5. **The rest: what other apps lack.** One each. Make as many pictures as there are good, different screens: 5 to 10 in all,
   which is the most the App Store takes (Google Play: 8). The user says how many? Do that. No good screen for another one? Take a new capture, never a second one of the same.

One short headline for each picture: `line1` small, up to about 22 characters, `line2` large, up to about 12. No `sub`.

## What you know, and what you ask

From the code and the store text you can fill in the name, the colours, the sentence and slot 2. The rest you can't see there, so suggest it and ask, in
one message, these three:

- **Proof.** "What proof do you have: a rating, a number of users, an award, something the press wrote?" Use it word for word. None? Use a fact
  you can check in the app, such as "No account" or "Works offline". Never make up a rating or a number, and never hint at one.
- **Slot 3.** Name the feature you would pick and why, and ask if that is the one people talk about.
- **The rest.** Name two to four features you would pick, and ask which ones other apps don't have. You may look at the store pages of similar apps if
  you can and the user says yes. A picture never names another app, and never says "only" or "first" unless the user can show it is true.

Did the user already answer one above? Don't ask it again.

## Then

1. See what is there with exactly this, nothing added: `ls -a . marketing marketing/raw 2>/dev/null; true`. Read `marketing/aso.json` only if it is listed.
2. Write the settings to `marketing/aso-viral.json`, so the pictures the user already has stay as they are. Take what is right from `marketing/aso.json`, with
   `"look": "ribbon"` and `"out": "marketing/screenshots-viral"`. Leave `headlines` out, unless it points to a folder of its own. Run every command with it:
   `ASO_CONFIG=marketing/aso-viral.json FRAMED panorama preview`.
3. Use the captures that are there and make only what is missing (section 4 of `ROOT/SKILL.md`). Bright, full screens sell better than empty ones.
4. Give slots 2 and up a `focus`: the part of the capture the headline is about, which then comes out of the phone. A wide card works best, up to a quarter of the
   screen's height. Put its edges between two rows, so no line of text is cut. Slot 1 and the iPad show no `focus`.
5. Run the preview and look at it. Is a row cut in half, does a label hide something, is a word too small? Fix it and run it again. When it is right, `open` it
   on the user's screen with the plan next to it, one line for each slot, and wait for their yes. One yes is enough.
6. Run `ASO_CONFIG=marketing/aso-viral.json FRAMED panorama`, open every picture, and say where they are (`marketing/screenshots-viral-panorama`).

It is a good order for a store page, not a promise of downloads. Don't promise any.
