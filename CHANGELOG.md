# Changelog

**Italiano** · [English](CHANGELOG.en.md) · [Français](CHANGELOG.fr.md)

## 0.3.1 — 2026-12-15

- Lingua di sistema per default; fallback inglese per locale assente o non supportata.
- `--set-language=IT|EN|FR` salva la scelta; `--set-language=auto` la rimuove.
- `--lang` resta un override temporaneo. Help e documentazione trilingue aggiornati.

## 0.3.0 — 2026-12-15

- Italiano, inglese e francese per help, CLI, errori, popup, pulsanti e catalogo.
- `--lang=it|en|fr`, rilevamento dalla locale ed ereditarietà della lingua nel servizio.
- Voci native LESSAC (inglese americano) e SIWIS (francese), con frasi tematiche
  e lettura dei messaggi offline. Profili italiani approvati invariati.
- README, changelog e note sulle dipendenze disponibili nelle tre lingue.
- I testi personalizzati e lo storico conservano il contenuto originale.

## 0.2.0 — 2026-12-15

- Storico locale persistente degli ultimi 100 avvisi, senza duplicati dovuti
  alle ripetizioni sonore o agli start su un servizio già attivo.
- `suona --history` mostra gli ultimi due messaggi; `--history=N` e `--history N`
  consentono di richiederne da 1 a 100, anche con servizio spento.
- Sezione nel popup con testo completo, scorrimento e selezione 2, 10, 20…100.
- Scritture atomiche, lock tra processi e archivio privato; i collaudi sono
  riconoscibili tramite etichetta TEST CODEX.

## 0.1.0 — 2026-12-15

Prima release pubblica di Suona.

- Promemoria in background tramite servizio systemd utente, con istanza unica,
  arresto circoscritto, intervallo configurabile, conteggio finito e snooze.
- 84 melodie originali in sette temi, selezione casuale o indicizzata,
  catalogo completo e demo sequenziale.
- Notifiche desktop con azioni Stop/Snooze e finestra per il messaggio completo,
  conteggio residuo e tempo stimato.
- Parlato locale Piper: sette voci italiane con profili approvati, frasi tematiche
  e lettura dei messaggi personalizzati.
- Preparazione e installazione da clone, senza distribuire modelli vocali,
  audio generato o configurazioni personali.
- Comando `suona --version`, documentazione e licenza MIT.

Richiede una sessione desktop Ubuntu; non riparte al boot e non è garantita la
persistenza dopo il logout. Visibilità e azioni delle notifiche dipendono dal
desktop. I modelli vocali esterni mantengono le proprie licenze.
