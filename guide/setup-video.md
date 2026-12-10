# Set up the voice

Only for a video with a voice. Without one nothing has to be installed.

Once per Mac, about 1.3 GB, Apple silicon only. Needs Node 22+, `ffmpeg` and `uv` (`brew install node ffmpeg uv`).
`REPO` is the real path of the folder that holds `SKILL.md`: what `cd <that folder> && pwd -P` prints.

```sh
mkdir -p ~/.aso-voice && cd ~/.aso-voice
uv venv --python 3.12 venv
uv pip install --python venv/bin/python -r REPO/voice-requirements.txt
HF_HUB_CACHE=$PWD/hf/hub venv/bin/python -c "from huggingface_hub import hf_hub_download as d
for f in ('config.json','kokoro-v1_0.pth','voices/af_heart.pt'): d('hexgrad/Kokoro-82M', f)"
npm install --prefix . hyperframes@0.9.107
export HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_NO_UPDATE_CHECK=1     # no usage report, no look for updates
node_modules/.bin/hyperframes browser ensure    # its own copy of Chrome
```
