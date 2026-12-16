---
name: ad
description: Make only the video ad for an app, from its screenshots. An opening question, words that jump in, and zooms on the part that matters.
argument-hint: "[calm, playful or bold, who the app is for, the opening question, a man's or woman's voice, or a language]"
disable-model-invocation: true
---

# Only the ad

Make the video ad, `FRAMED ad`, and no store pictures and no calm video. The user said: $ARGUMENTS (if that is not filled in, go by their own words)

`ROOT` is `${CLAUDE_PLUGIN_ROOT}`, or, if your agent left that as it is, the folder two above this file.
Read these two first, together, with your Read tool: `ROOT/SKILL.md` (the rules, the settings and the commands; all of its
rules count here too) and `ROOT/guide/video.md`. Any other file in `guide/` only if you need it,
and `FRAMED` is `ROOT/bin/framed`. Then:

1. See what is there with exactly this, nothing added: `ls -a . marketing marketing/raw 2>/dev/null; true`. Read `marketing/aso.json` only if it is listed.
2. Check if the voice is there ("With or without a voice"). If not, the user chooses in the step where you show the lines.
3. Use the `marketing/aso.json`, captures and headlines that are there. Make only what is missing (sections 2 to 4). You may
   write the settings as a draft before the user's yes.
4. Choose 3 or 4 slides and write the `hook` and a `focus` for each, as in "An ad that sells".
5. Run `FRAMED ad preview` and look at it. Fix what is cut off and run it again. When it is right, `open` it on the user's screen, tell them so, list the opening question and the line of each screen in a few words, say which voice will read it or that it has none, and wait for their yes. One yes is enough.
6. Run `FRAMED ad`, look at the frames, fix what is cut off, and run it again if needed.
7. Open the ad for them (`open <file>`), say where it is, show the lines after `CHECK THE VOICE` as a question, and ask the user to listen to it. Without a voice, ask them to watch it.
8. Write the post text, as in "Share it", and show it to them.
