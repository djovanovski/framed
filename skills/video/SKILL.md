---
name: video
description: Make only the calm video with a voice for an app, from its screenshots. The words light up as they are read; no zooms.
argument-hint: "[what to show, a man's or woman's voice, or a language]"
disable-model-invocation: true
---

# Only the video

Make the calm video, `ASO video`, and no store pictures and no ad. The user said: $ARGUMENTS

Read these two first, together, with your Read tool: `${CLAUDE_PLUGIN_ROOT}/SKILL.md` (the rules, the settings and the commands; all of its
rules count here too) and `${CLAUDE_PLUGIN_ROOT}/guide/video.md`. Any other file in `guide/` only if you need it,
and `ASO` is `${CLAUDE_PLUGIN_ROOT}/bin/aso`. Then:

1. Check that the video part is set up ("Is it set up?").
2. Use the `marketing/aso.json`, captures and headlines that are there. Make only what is missing (sections 2 to 4). You may
   write the settings as a draft before the user's yes.
3. Show the user the 3 or 4 screens and the line of each one, say which voice will read it, and wait for their yes. One yes is enough.
4. Run `ASO video`, look at the frames, fix what is wrong, and run it again if needed.
5. Say where the video is, show the lines after `CHECK THE VOICE` as a question, and ask the user to listen to it.
