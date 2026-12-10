---
name: banners
description: Make only the two wide App Store pictures for an app, the product page header and the search results picture.
argument-hint: "[the headline, which screens, or a language]"
disable-model-invocation: true
---

# Only the header and the search picture

Make the two wide pictures, `ASO banners`, and no store pictures and no video. The user said: $ARGUMENTS

Read these two first, together, with your Read tool: `${CLAUDE_PLUGIN_ROOT}/SKILL.md` (the rules, the settings and the commands; all of its
rules count here too) and `${CLAUDE_PLUGIN_ROOT}/guide/banners.md`. Any other file in `guide/` only if you need it,
and `ASO` is `${CLAUDE_PLUGIN_ROOT}/bin/aso`. Then:

1. Use the `marketing/aso.json`, captures and headlines that are there. Make only what is missing (sections 2 to 4). You may
   write the settings as a draft before the user's yes.
2. Choose the headline and up to three screens.
3. Show the user the headline and the screens, and wait for their yes. One yes is enough.
4. Run `ASO banners`, look at both pictures and at their safe areas, and fix what is wrong.
5. Say where they are, and where they go in App Store Connect.
