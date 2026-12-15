# Suona

[Italiano](README.md) · [English](README.en.md) · **Français**

Version **0.3.1** · [Journal des modifications](CHANGELOG.fr.md)

Rappels sonores et vocaux pour le bureau Ubuntu. Ce petit utilitaire Bash/Python
lance un **service systemd utilisateur** indépendant, rend immédiatement la main
et continue après la fermeture du terminal ou de l’agent qui l’a lancé.

- 84 mélodies originales : 12 par thème, avec rythmes, timbres et accords distincts.
- Nombre de répétitions facultatif, intervalle configurable et pause temporaire.
- Notification avec arrêt/pause ; fenêtre du message complet avec répétitions
  restantes et estimation du temps avant fermeture.
- Parole Piper hors ligne : sept voix italiennes, une anglaise et une française.
- Historique persistant de 100 messages, dont deux affichés par défaut.
- Instance unique ; l’arrêt ne concerne que le service Suona.

## Prérequis

Bureau Ubuntu avec Python **3.12 ou ultérieur** (par exemple Ubuntu 24.04), Bash,
systemd utilisateur, D-Bus de session et audio PulseAudio/PipeWire. Le worker
utilise Python système, PyGObject, Gio et GTK 3 ; Piper utilise un environnement
virtuel séparé. FFmpeg prépare les échantillons vocaux.

Installer une fois les dépendances système si elles sont absentes :

```bash
sudo apt install git python3 python3-venv python3-gi gir1.2-gtk-3.0 ffmpeg pulseaudio-utils util-linux
```

La préparation nécessite Internet pour télécharger Piper et les modèles, ainsi
que plusieurs centaines de Mo libres. **L’exécution est hors ligne et sans sudo.**
Les modèles sont externes : consulter [les dépendances tierces](THIRD_PARTY.fr.md).

## Installation

```bash
git clone https://github.com/ottaviane/suona.git
cd suona
SUONA_LANG=fr ./setup.sh
SUONA_LANG=fr ./install.sh
~/.local/bin/suona --lang=fr --help
```

`setup.sh` crée `.venv-voice`, télécharge les modèles ONNX/configurations et génère
les WAV sans les jouer. `install.sh` copie l’exécutable, les modules, ressources,
traductions et unité utilisateur ; il ne démarre pas le service et ne l’active
pas au boot. Arrêter tout rappel actif avec `suona --stop` avant installation.

Ajouter `~/.local/bin` au PATH si nécessaire. Conserver le dossier du clone :
la parole personnalisée utilise son environnement Piper et ses modèles. Après
un déplacement, relancer `./install.sh` pour actualiser les chemins locaux.

## Utilisation

```bash
suona --lang=fr --start                          # maintenant, puis toutes les 20 s
suona --lang=fr --start --interval=30 --count=3 --theme=SUCCESS
suona --lang=fr --start --count=1 --theme=ERROR.3 --message="Échec de l’importation"
suona --lang=fr --snooze=60
suona --lang=fr --status
suona --lang=fr --stop
suona --lang=fr --help
suona --version
suona --lang=fr --history                        # deux derniers messages
suona --lang=fr --history=20                     # vingt derniers, maximum 100
```

`--count=N` (aussi `--times N`) arrête après N lectures complètes. L’intervalle
est mesuré entre les débuts ; les lectures ne se chevauchent pas. `--snooze=N`
suspend les prochains signaux et conserve le compteur. Une séquence déjà
commencée peut se terminer pendant la pause. Sans compteur, le rappel continue
jusqu’à son arrêt explicite.

Un démarrage sur un service actif conserve ses réglages et sa pause. Pour les
changer : `--stop`, puis un nouveau `--start`.

### Langues

Ajouter `--lang=it`, `--lang=en` ou `--lang=fr` (aussi `--lang fr`) à toute commande.
Sinon, Suona examine `SUONA_LANG`, la préférence enregistrée, puis `LC_ALL`,
`LC_MESSAGES` et `LANG`. La langue du système est donc utilisée par défaut ;
une locale absente ou non prise en charge utilise l’anglais.

```bash
suona --set-language=FR       # enregistrer le français pour les prochaines commandes
suona --set-language=EN       # enregistrer l’anglais
suona --set-language=IT       # enregistrer l’italien
suona --set-language=auto     # langue du système, repli sur l’anglais
```

Les codes sont insensibles à la casse ; `--set-language FR` est aussi accepté.
Le choix privé est enregistré dans `~/.config/suona/preferred-language` et survit
au redémarrage. `--lang=en` remplace la langue pour une seule commande sans modifier
ce choix. L’enregistrement ne démarre pas Suona et ne modifie pas un rappel actif. Aide, messages/erreurs CLI,
catalogue, fenêtre et boutons sont traduits. Options, thèmes et noms des voix
restent identiques.

Le service conserve la langue choisie au démarrage. Voix par défaut : PAOLA pour
l’italien, LESSAC pour l’anglais américain, SIWIS pour le français. Une `--voce`
explicite remplace la voix par défaut. Les phrases des thèmes suivent la langue
de la voix. Les messages personnalisés et l’historique ne sont jamais traduits
automatiquement. Les sept profils italiens approuvés restent inchangés ; Lessac
et Siwis utilisent leurs paramètres d’origine. Les scripts de préparation et
d’installation suivent la même sélection par locale/environnement, par exemple
`SUONA_LANG=fr ./install.sh`.

### Thèmes et catalogue

`SUCCESS`, `ERROR`, `WARNING`, `ALARM`, `INFO`, `QUESTION`, `WAIT`.

`--theme=ERROR` choisit parmi douze mélodies sans répétition consécutive.
`--theme=ERROR.3` sélectionne toujours la troisième. `--alarm=N` sélectionne
l’identifiant global 1–84 ; `--alarm=0` choisit dans tous les thèmes. Un `--alarm`
explicite est prioritaire sur `--theme`. Toutes les notes, accords compris,
appartiennent à la gamme de Do majeur.

```bash
suona --lang=fr --catalog
suona --lang=fr --test --theme=SUCCESS.1      # essai unique au premier plan
suona --lang=fr --demo --theme=ERROR         # séquence en arrière-plan
```

### Parole

```bash
suona --lang=fr --start --count=1 --theme=QUESTION \
  --vocal --speak-message --message="Votre confirmation est nécessaire pour continuer."
```

`--vocal` ajoute la phrase du thème après la mélodie. `--speak-message` lit
`--message`, explicitement fourni et non vide. Ensemble : mélodie, phrase du
thème, puis texte personnalisé. La synthèse a lieu une fois par démarrage,
puis le résultat est réutilisé.

`--voce=NOM` sélectionne PAOLA, SERENA, UGO, MIRO, GIORGIO, DII, RICCARDO (italien),
LESSAC (anglais) ou SIWIS (français), sans distinction de casse. Choisir une voix
seul n’active pas la parole. Les profils de `voice-profiles.json` sont partagés
entre messages et phrases thématiques. Les réglages privés peuvent résider dans
`~/.config/suona/voice-profiles.json` et ne sont pas distribués. Après une
modification, régénérer les phrases de la voix et réinstaller :

```bash
.venv-voice/bin/python -B generate_vocals.py --voce=SIWIS
./install.sh
```

### Notifications du bureau

Les actions **Arrêter la notification sonore** et **Pause de 60 secondes** sont
gérées par le service, même après fermeture du terminal. Seul Suona est arrêté.
La fenêtre complète renvoie à la ligne et fait défiler les longs textes ; GNOME
peut tronquer sa bannière native et en contrôle la couleur de fond.

Actions et visibilité dépendent du bureau et de ses réglages. Ne pas déranger et
les notifications désactivées sont respectés. `--test-mode` identifie les essais
avec une fenêtre rouge, TEST CODEX et une icône rouge :

```bash
suona --lang=fr --start --test-mode --theme=INFO --count=1 --message="Essai de Suona"
```

Le service survit au terminal, **pas à la déconnexion du bureau ni au redémarrage**.
Il ne démarre pas automatiquement au boot.

### Historique des messages

`--history` affiche les deux derniers messages avec date/heure, thème et texte
complet, les plus récents d’abord. `--history=10` ou `--history 10` en demande dix ;
tout nombre de 1 à 100 est accepté, même à l’arrêt. La section **Derniers messages**
de la fenêtre propose 2, 10, 20…100 messages, sélectionnables et avec défilement.

Au plus 100 messages sont conservés, un par démarrage effectif. Répétitions
sonores, pause et démarrages redondants ne créent pas de doublons. Les essais
sont marqués TEST CODEX ; `--test` au premier plan n’est pas enregistré.
L’historique est local et privé, dans `~/.local/state/suona` ou
`$XDG_STATE_HOME/suona`. Il survit à l’arrêt, la déconnexion et au redémarrage,
et n’est jamais publié. La collecte commence en version 0.2.0 ; les anciens
messages ne sont pas reconstruits.

## Développement et vérifications

```bash
bash -n suona install.sh setup.sh
SUONA_LANG=it python3 -B test_voice_profiles.py
python3 -B test_i18n.py
SUONA_LANG=it python3 -B test_history.py
SUONA_LANG=it python3 -B test_distribution.py
```

Ces vérifications sont silencieuses, sans bureau, modèles ou lecture audio.
Les autres `test_*.py` sont des essais d’intégration du bureau : ils peuvent jouer
des sons ou démarrer/arrêter Suona. Les lancer uniquement sans rappel opérationnel.
`verify_detached.py` contrôle l’indépendance du processus appelant. Les rapports
restent locaux.

`generate_alarms.py` régénère les mélodies avec la bibliothèque standard Python.
`calibrate_voices.py` propose des profils et des comparaisons A/B sans remplacer
les profils actifs approuvés. La qualité perçue nécessite toujours une écoute.

Diagnostic : `journalctl --user -u suona.service`. Installation dans
`~/.local/bin`, `~/.local/lib/suona`, `~/.local/share/suona` et
`~/.config/systemd/user/suona.service`. Configuration dans `~/.config/suona` ;
état temporaire dans `$XDG_RUNTIME_DIR`. Aucun framework applicatif nécessaire.

Le dépôt exclut environnements virtuels, modèles, audio généré, sauvegardes,
réglages personnels, directives des agents et enregistrements/historiques locaux.

## Licence

Le code et les générateurs originaux de Suona sont sous [licence MIT](LICENSE).
Tout le monde peut les utiliser, modifier et redistribuer, y compris à des fins
commerciales, en conservant la notice. Les dépendances/modèles externes gardent
leurs licences : voir [THIRD_PARTY.fr.md](THIRD_PARTY.fr.md).
