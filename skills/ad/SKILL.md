---
name: ad
description: Make only the video ad for an app, from its screenshots. An opening question, words that jump in, and zooms on the part that matters.
argument-hint: "[who the app is for, the opening question, a man's or woman's voice, or a language]"
disable-model-invocation: true
---

# Only the ad

Make the video ad, `ASO ad`, and no store pictures and no calm video. The user said: $ARGUMENTS

`${CLAUDE_PLUGIN_ROOT}/SKILL.md` has the rules, the settings and the commands. Read it first, on its own with your Read tool. All of its rules count here too,
and `ASO` is `${CLAUDE_PLUGIN_ROOT}/bin/aso`. Then:

1. Check that the video part is set up (its section "Set up video"). If not, say what it needs and how large it is, and ask.
2. Use the `marketing/aso.json`, captures and headlines that are there. Make only what is missing (sections 2 to 4). You may
   write the settings as a draft before the user's yes.
3. Choose 3 or 4 slides and write the `hook` and a `focus` for each, as in "An ad that sells" in section 5.
4. Show the user the opening question, the line of each screen and the part that pops out, say which voice will read it ("Choose the voice"), and wait for their yes. One yes is enough.
5. Run `ASO ad`, look at the frames, fix what is cut off, and run it again if needed.
6. Say where the ad is, show the lines after `CHECK THE VOICE` as a question, and ask the user to listen to it.
