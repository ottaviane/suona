# Dépendances et voix tierces

[Italiano](THIRD_PARTY.md) · [English](THIRD_PARTY.en.md) · **Français**

Le dépôt contient le code de Suona et les générateurs de mélodies originales.
Il ne contient ni Piper, ni modèles ONNX, ni WAV vocaux générés.

- [Piper](https://github.com/OHF-Voice/piper1-gpl), installé séparément via
  `requirements-voice.txt` : le paquet utilisé déclare GPL-3.0-or-later.
- PyGObject/GTK/Gio, FFmpeg, systemd, util-linux et le backend audio sont des
  dépendances système distribuées par leurs projets respectifs.

## Modèles vocaux

Les licences des modèles/données et les obligations d’attribution restent celles
des dépôts et fiches des modèles. La licence du code de Suona n’accorde aucun
droit supplémentaire sur ces ressources. Vérifier leurs conditions avant usage
ou redistribution des modèles et de l’audio produit ; aucune licence uniforme
n’est présumée pour toutes les voix.

| Voix | Dépôt externe |
| --- | --- |
| Lessac (anglais) | [rhasspy/piper-voices — lessac](https://huggingface.co/rhasspy/piper-voices/tree/main/en/en_US/lessac/medium) |
| Siwis (français) | [rhasspy/piper-voices — siwis](https://huggingface.co/rhasspy/piper-voices/tree/main/fr/fr_FR/siwis/medium) |
| Paola | [rhasspy/piper-voices — paola](https://huggingface.co/rhasspy/piper-voices/tree/main/it/it_IT/paola/medium) |
| Serena | [rhasspy/piper-voices — serena](https://huggingface.co/rhasspy/piper-voices/tree/main/it/it_IT/serena/high) |
| Ugo | [Einrich99/PiperTTS-UGO-Italian](https://huggingface.co/Einrich99/PiperTTS-UGO-Italian) |
| Miro | [Phoonnx/pipertts_it-IT_miro](https://huggingface.co/Phoonnx/pipertts_it-IT_miro) |
| Giorgio | [ruslanmv/hp-piper-voices — giorgio](https://huggingface.co/ruslanmv/hp-piper-voices/tree/main/it/it_IT/giorgio/high) |
| Dii | [Phoonnx/pipertts_it-IT_dii](https://huggingface.co/Phoonnx/pipertts_it-IT_dii) |
| Riccardo | [rhasspy/piper-voices — riccardo](https://huggingface.co/rhasspy/piper-voices/tree/main/it/it_IT/riccardo/x_low) |


`download_voices.py` télécharge uniquement ONNX et configurations JSON, sans
charger de checkpoints Python/pickle. `voice-models/*-source.json` indique dépôt,
révision et chemin. Les révisions enregistrées sont réutilisées ; le premier
téléchargement sans fiche détermine et enregistre la révision actuelle. Les
fichiers existants ne sont pas remplacés.
