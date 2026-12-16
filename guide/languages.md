# Other languages

Set `shots.headlines` to a folder such as `marketing/headlines` and write one file per locale,
`en-US.json` included: `[{"id": "<slide name>", "line1": "", "line2": "", "sub": ""}]`. Put that
language's screenshots in `marketing/raw/<locale>/` (iPad: `marketing/raw/ipad/<locale>/`). List right-to-left locales in `shots.rtl`.
Then run `FRAMED shots en-US de-DE`.

`FRAMED video es-ES` makes `video-es-ES.mp4` from the same files. In a language without a voice it is a video without one. The voice speaks English, Spanish (one reading for
Spain and Latin America), French, Italian, Portuguese (as in Brazil) and Hindi. Suggest that a native speaker listens to it.
The first time, the command names a voice file to download (about 0.5 MB), and macOS may need its own speech model to check
that language (the English one is about 150 MB to download and 400 MB on disk, the others were not measured). Ask the user
before both.
