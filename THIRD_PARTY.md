# Dipendenze e voci esterne

**Italiano** · [English](THIRD_PARTY.en.md) · [Français](THIRD_PARTY.fr.md)

Il repository contiene il codice di Suona e i generatori delle melodie. Non
contiene Piper, modelli vocali ONNX o WAV generati dalle voci.

- [Piper](https://github.com/OHF-Voice/piper1-gpl), installato separatamente da
  `requirements-voice.txt`: il pacchetto utilizzato dichiara GPL-3.0-or-later.
- PyGObject/GTK/Gio, FFmpeg, systemd, util-linux e il backend audio sono
  dipendenze di sistema, distribuite dai rispettivi progetti.

## Modelli vocali

Le licenze dei modelli, dei dataset e gli eventuali obblighi di attribuzione
restano quelli indicati nei repository e nelle relative model card. La licenza
del codice di Suona non concede diritti aggiuntivi su queste risorse. Verificare
le condizioni alla fonte prima dell'utilizzo o della redistribuzione di modelli
e audio prodotto; non si presume una licenza uniforme per tutte le voci.

| Voce | Repository esterno |
| --- | --- |
| Lessac (inglese) | [rhasspy/piper-voices — lessac](https://huggingface.co/rhasspy/piper-voices/tree/main/en/en_US/lessac/medium) |
| Siwis (francese) | [rhasspy/piper-voices — siwis](https://huggingface.co/rhasspy/piper-voices/tree/main/fr/fr_FR/siwis/medium) |
| Paola | [rhasspy/piper-voices — paola](https://huggingface.co/rhasspy/piper-voices/tree/main/it/it_IT/paola/medium) |
| Serena | [rhasspy/piper-voices — serena](https://huggingface.co/rhasspy/piper-voices/tree/main/it/it_IT/serena/high) |
| Ugo | [Einrich99/PiperTTS-UGO-Italian](https://huggingface.co/Einrich99/PiperTTS-UGO-Italian) |
| Miro | [Phoonnx/pipertts_it-IT_miro](https://huggingface.co/Phoonnx/pipertts_it-IT_miro) |
| Giorgio | [ruslanmv/hp-piper-voices — giorgio](https://huggingface.co/ruslanmv/hp-piper-voices/tree/main/it/it_IT/giorgio/high) |
| Dii | [Phoonnx/pipertts_it-IT_dii](https://huggingface.co/Phoonnx/pipertts_it-IT_dii) |
| Riccardo | [rhasspy/piper-voices — riccardo](https://huggingface.co/rhasspy/piper-voices/tree/main/it/it_IT/riccardo/x_low) |

`download_voices.py` scarica solamente ONNX e configurazioni JSON, senza caricare
checkpoint Python/pickle. I file `voice-models/*-source.json` registrano repository,
revisione e percorso. Per i modelli con revisione registrata viene riutilizzata
quella revisione; al primo download di una voce senza record viene risolta e
registrata la revisione corrente. I file già presenti non vengono sovrascritti.
