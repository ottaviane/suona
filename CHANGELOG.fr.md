# Journal des modifications

[Italiano](CHANGELOG.md) · [English](CHANGELOG.en.md) · **Français**

## 0.3.1 — 2026-12-15

- Langue du système par défaut ; repli sur l’anglais si la locale est absente ou non prise en charge.
- `--set-language=IT|EN|FR` enregistre le choix ; `--set-language=auto` le supprime.
- `--lang` reste temporaire. Aide et documentation trilingues actualisées.

## 0.3.0 — 2026-12-15

- Italien, anglais et français pour l’aide, les messages/erreurs CLI, la fenêtre,
  les boutons et le catalogue.
- `--lang=it|en|fr`, détection de la locale et conservation de la langue dans le service.
- Voix natives LESSAC (anglais américain) et SIWIS (français), avec phrases des
  thèmes et messages personnalisés hors ligne. Profils italiens approuvés inchangés.
- README, journal des modifications et dépendances tierces dans les trois langues.
- Les messages personnalisés et l’historique conservent leur texte original.

## 0.2.0 — 2026-12-15

- Historique local privé et persistant des 100 derniers messages, sans doublons
  dus aux répétitions sonores ou aux démarrages redondants d’un service actif.
- `suona --history` affiche les deux derniers ; `--history=N` et `--history N`
  en demandent de 1 à 100, même lorsque le service est arrêté.
- Section de la fenêtre avec texte complet, défilement et sélection 2, 10, 20…100.
- Écritures atomiques, verrou entre processus et stockage privé ; essais TEST CODEX.

## 0.1.0 — 2026-12-15

Première version publique de Suona.

- Rappels par service systemd utilisateur indépendant, instance unique, arrêt
  limité à Suona, intervalle configurable, compteur fini et pause.
- 84 mélodies originales dans sept thèmes, sélection aléatoire/indexée,
  catalogue complet et démo séquentielle.
- Notifications avec arrêt/pause et fenêtre du message complet, compteur restant
  et estimation du temps avant fermeture.
- Parole Piper locale : sept voix italiennes avec profils approuvés, phrases
  thématiques et lecture de messages personnalisés.
- Préparation/installation depuis un clone sans distribuer modèles, audio
  généré ou réglages personnels.
- Commande `suona --version`, documentation et licence MIT.

Nécessite une session de bureau Ubuntu ; aucun démarrage au boot ni garantie
après déconnexion. Visibilité et actions dépendent du bureau. Les modèles
vocaux externes conservent leurs licences.
