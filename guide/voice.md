# Voices

| | Woman | Man |
|---|---|---|
| English, American | `af_heart` (what you get without asking) | `am_michael`, `am_fenrir`, `am_puck` |
| English, British | `bf_emma` | `bm_george` |
| Spanish | `ef_dora` | `em_alex` |
| French | `ff_siwis` | none |
| Italian | `if_sara` | `im_nicola` |
| Portuguese (Brazil) | `pf_dora` | `pm_alex` |
| Hindi | `hf_alpha` | `hm_omega` |

Each voice is a file of 0.5 MB that is downloaded once. Ask before that. If they want to hear samples, take one or two of their own
lines, name the voices and the size, and after their yes:

```sh
cd ~/.aso-voice && export HF_HOME=$PWD/hf HF_HUB_CACHE=$PWD/hf/hub
for v in am_michael am_fenrir am_puck bm_george; do
  venv/bin/python -c "import sys; from huggingface_hub import hf_hub_download as d
d('hexgrad/Kokoro-82M', 'voices/%s.pt' % sys.argv[1], revision=open('hf/hub/models--hexgrad--Kokoro-82M/refs/main').read())" $v
  mkdir -p "$TMPDIR/voices/$v"
  echo '["One of their lines."]' | HF_HUB_OFFLINE=1 venv/bin/python REPO/aso/voice.py "$TMPDIR/voices/$v" $v
done      # 0.wav in each folder is the first line
```

`REPO` is the real path of the folder that holds `SKILL.md`. Give the user the files under the names of the voices, or play them one by one with `afplay`, saying which is which.
