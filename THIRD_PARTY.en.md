# Third-party dependencies and voices

[Italiano](THIRD_PARTY.md) · **English** · [Français](THIRD_PARTY.fr.md)

The repository contains Suona code and original melody generators. It does not
contain Piper, ONNX voice models or generated speech WAV files.

- [Piper](https://github.com/OHF-Voice/piper1-gpl), installed separately through
  `requirements-voice.txt`: the package used declares GPL-3.0-or-later.
- PyGObject/GTK/Gio, FFmpeg, systemd, util-linux and the audio backend are system
  dependencies distributed by their respective projects.

## Voice models

Model/dataset licenses and attribution requirements remain those in the source
repositories and model cards. Suona's code license grants no additional rights
in those resources. Check their terms before using or redistributing models or
produced audio; no uniform license is assumed for every voice.

| Voice | External repository |
| --- | --- |
| Lessac (English) | [rhasspy/piper-voices — lessac](https://huggingface.co/rhasspy/piper-voices/tree/main/en/en_US/lessac/medium) |
| Siwis (French) | [rhasspy/piper-voices — siwis](https://huggingface.co/rhasspy/piper-voices/tree/main/fr/fr_FR/siwis/medium) |
| Paola | [rhasspy/piper-voices — paola](https://huggingface.co/rhasspy/piper-voices/tree/main/it/it_IT/paola/medium) |
| Serena | [rhasspy/piper-voices — serena](https://huggingface.co/rhasspy/piper-voices/tree/main/it/it_IT/serena/high) |
| Ugo | [Einrich99/PiperTTS-UGO-Italian](https://huggingface.co/Einrich99/PiperTTS-UGO-Italian) |
| Miro | [Phoonnx/pipertts_it-IT_miro](https://huggingface.co/Phoonnx/pipertts_it-IT_miro) |
| Giorgio | [ruslanmv/hp-piper-voices — giorgio](https://huggingface.co/ruslanmv/hp-piper-voices/tree/main/it/it_IT/giorgio/high) |
| Dii | [Phoonnx/pipertts_it-IT_dii](https://huggingface.co/Phoonnx/pipertts_it-IT_dii) |
| Riccardo | [rhasspy/piper-voices — riccardo](https://huggingface.co/rhasspy/piper-voices/tree/main/it/it_IT/riccardo/x_low) |


`download_voices.py` downloads only ONNX and JSON configurations, without loading
Python/pickle checkpoints. `voice-models/*-source.json` records repository,
revision and path. Recorded revisions are reused; the first download without a
record resolves and records the current revision. Existing files are not overwritten.
