---
name: app-preview
description: Make the App Store's own video for an app (an App Preview), from its screenshots. Only the app's screens, full size, one line on each, 886x1920, 15 to 30 seconds.
argument-hint: "[what to show, calm, playful or bold, a man's or woman's voice, or a language]"
disable-model-invocation: true
---

# Only the App Preview

Make the App Store's video, `FRAMED app-preview`, and nothing else. The user said: $ARGUMENTS (if that is not filled in, go by their own words)

`ROOT` is `${CLAUDE_PLUGIN_ROOT}`, or, if your agent left that as it is, the folder two above this file.
Read these two first, together, with your Read tool: `ROOT/SKILL.md` (the rules, the settings and the commands; all of its
rules count here too) and `ROOT/guide/video.md`. Any other file in `guide/` only if you need it,
and `FRAMED` is `ROOT/bin/framed`. Then:

1. See what is there with exactly this, nothing added: `ls -a . marketing marketing/raw 2>/dev/null; true`. Read `marketing/aso.json` only if it is listed.
2. Check if the voice is there ("With or without a voice"). If not, the user chooses in the step where you show the lines.
3. Use the `marketing/aso.json`, captures and headlines that are there. Make only what is missing (sections 2 to 4). You may
   write the settings as a draft before the user's yes. Follow "The App Store's own video" in the guide.
4. Run `FRAMED app-preview preview` and look at it. Fix what is wrong and run it again. When it is right, `open` it on the user's screen, tell them so, list the line of each screen, say which voice will read it or that it has none, and wait for their yes. One yes is enough.
5. Run `FRAMED app-preview`, look at the frames, fix what is wrong, and run it again if needed.
6. Open the video for them (`open <file>`), say where it is, show the lines after `CHECK THE VOICE` as a question, and ask the user to listen to it. Without a voice, ask them to watch it.
7. Tell them how to upload it: App Store Connect, the app's page, the iPhone media, App Previews. Its cover is the picture next to it, and
   they choose the poster frame there. Framed does not upload.
