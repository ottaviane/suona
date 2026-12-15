# Changelog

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
