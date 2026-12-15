# Suona

**Italiano** · [English](README.en.md) · [Français](README.fr.md)

Versione **0.3.1** · [Changelog](CHANGELOG.md)

Promemoria acustici e vocali per il desktop Ubuntu. Una piccola utility Bash e
Python che avvia un servizio **systemd utente**, restituisce subito il controllo
al terminale e continua a funzionare quando il terminale o l'agente che l'ha
avviata termina.

- 84 melodie originali: 12 per tema, con ritmi, timbri e accompagnamenti diversi.
- Conteggio finito, intervallo configurabile e pausa temporanea.
- Notifica desktop con azioni di arresto e pausa; finestra con messaggio completo,
  riproduzioni residue e tempo stimato alla conclusione.
- Parlato locale con Piper: sette voci italiane, una inglese e una francese.
- Istanza unica e arresto circoscritto al servizio dell'utility.

## Requisiti

Ubuntu desktop con Python **3.12 o successivo** (per esempio Ubuntu 24.04), Bash,
systemd utente, D-Bus di sessione e audio PulseAudio/PipeWire. Il worker usa
Python di sistema con PyGObject, Gio e GTK 3; Piper usa un ambiente virtuale
separato. FFmpeg prepara i campioni vocali.

Se le dipendenze di sistema non sono già presenti, installarle una volta:

```bash
sudo apt install git python3 python3-venv python3-gi gir1.2-gtk-3.0 ffmpeg pulseaudio-utils util-linux
```

La preparazione richiede Internet per scaricare Piper e i modelli vocali, oltre a
diverse centinaia di MB liberi. **L'esecuzione ordinaria è offline e senza sudo.**
I modelli vocali sono esterni: consultare [THIRD_PARTY.md](THIRD_PARTY.md) prima
di scaricarli o redistribuire l'audio prodotto.

## Installazione

```bash
git clone https://github.com/ottaviane/suona.git
cd suona
./setup.sh
./install.sh
~/.local/bin/suona --help
```

`setup.sh` crea `.venv-voice`, scarica ONNX/configurazioni e genera i WAV senza
riprodurli. `install.sh` copia eseguibile, moduli, asset e unità utente; non avvia
il servizio e non lo abilita al boot. Se un avviso è attivo, l'installer chiede
prima di arrestarlo con `suona --stop`.

Aggiungere `~/.local/bin` al PATH se necessario. Conservare la cartella del clone:
il parlato personalizzato usa il suo ambiente Piper e i suoi modelli. Dopo uno
spostamento, rieseguire `./install.sh` per aggiornare i percorsi locali.

## Uso

```bash
suona --start                           # subito, poi ogni 20 secondi fino a stop
suona --start --interval=30 --count=3 --theme=SUCCESS
suona --start --count=1 --theme=ERROR.3 --message="Importazione fallita"
suona --snooze=60
suona --status
suona --stop
suona --help
suona --version
suona --history                        # ultimi due messaggi
suona --history=20                     # ultimi venti (massimo 100)
```

`--count=N` (anche `--times N`) arresta dopo N riproduzioni complete. L'intervallo
è misurato tra gli inizi; le riproduzioni non si sovrappongono. `--snooze=N`
sospende i segnali successivi, preservando il conteggio. Una sequenza già iniziata
può completarsi durante la pausa.

Un nuovo `--start` su un servizio già attivo conserva le impostazioni in corso.
Per cambiarle: `--stop`, poi un nuovo `--start`. Senza `--count` il servizio
continua fino all'arresto esplicito.

### Temi e catalogo

`SUCCESS`, `ERROR`, `WARNING`, `ALARM`, `INFO`, `QUESTION`, `WAIT`.

`--theme=ERROR` sceglie casualmente fra le dodici melodie del tema, evitando
ripetizioni consecutive. `--theme=ERROR.3` seleziona sempre la terza.
`--alarm=N` seleziona un ID globale 1–84; `--alarm=0` sceglie fra tutti i temi.
Un `--alarm` esplicito prevale sul tema.

```bash
suona --catalog                  # melodie, indici, durate e voci
suona --test --theme=SUCCESS.1    # singola prova sonora, in primo piano
suona --demo --theme=ERROR       # tutte le melodie ERROR, in background
```

### Lingue

Interfaccia, help, catalogo, errori, popup e pulsanti sono disponibili in italiano,
inglese e francese. Aggiungere `--lang=it`, `--lang=en` o `--lang=fr` a qualsiasi
comando (anche `--lang FR`, senza distinzione di maiuscole). Senza opzione:
`SUONA_LANG`, preferenza memorizzata, poi `LC_ALL`, `LC_MESSAGES`, `LANG`.
La lingua di sistema viene quindi usata per default; se non supportata o non
impostata si usa l’inglese.

Per salvare una scelta definitiva, persistente anche dopo riavvio:

```bash
suona --set-language=FR       # francese per i prossimi comandi e nuovi avvii
suona --set-language=EN       # inglese
suona --set-language=IT       # italiano
suona --set-language=auto     # torna alla lingua di sistema, fallback inglese
```

La preferenza è privata, in `~/.config/suona/preferred-language`.
`--lang=en` cambia solo il singolo comando, senza modificare la preferenza.
Il salvataggio non avvia Suona e non modifica un avviso già attivo.

```bash
suona --lang=en --help
suona --lang=fr --catalog
suona --lang=fr --start --count=1 --theme=SUCCESS --vocal
```

Il servizio conserva la lingua scelta all’avvio, indipendentemente dal terminale.
Le voci predefinite sono PAOLA per italiano, LESSAC per inglese americano, SIWIS
per francese. `--voce` prevale sulla voce predefinita della lingua. Le frasi
vocali seguono la lingua della voce scelta. I messaggi personalizzati e lo
storico non vengono tradotti automaticamente. I sette profili italiani approvati
sono invariati; Lessac e Siwis usano i parametri originali dei rispettivi modelli.
I nomi delle opzioni, dei temi e delle voci restano identici nelle tre lingue.
Per usare gli script di preparazione/installazione in un’altra lingua:
`SUONA_LANG=fr ./setup.sh` e `SUONA_LANG=fr ./install.sh`.

### Parlato

```bash
suona --start --count=1 --theme=QUESTION --voce=SERENA \
  --vocal --speak-message --message="È necessaria la tua conferma per proseguire."
```

- `--vocal`: aggiunge una frase del tema dopo la melodia.
- `--speak-message`: pronuncia il messaggio personalizzato; richiede `--message`.
- Usati insieme: melodia, frase del tema e poi messaggio.
- `--voce=NOME`: PAOLA (predefinita), SERENA, UGO, MIRO, GIORGIO, DII, RICCARDO, LESSAC (en), SIWIS (fr).
  I nomi non distinguono maiuscole e minuscole.

Il messaggio viene sintetizzato una volta per avvio e riutilizzato. I profili in
`voice-profiles.json` sono condivisi da messaggi e frasi tematiche; gli eventuali
override personali in `~/.config/suona/voice-profiles.json` non sono distribuiti.
Dopo modifiche a un profilo, rigenerare le frasi della voce interessata:

```bash
.venv-voice/bin/python -B generate_vocals.py --voce=SERENA
./install.sh
```

### Notifiche desktop

Le azioni **Ferma notifica acustica** e **Pausa 60 secondi** sono gestite dal
servizio e rimangono disponibili dopo la chiusura del terminale. La prima ferma
solo Suona. Il popup completo va a capo e consente di leggere messaggi lunghi;
il banner GNOME può troncarli e il suo colore è controllato dal desktop.

Azioni, visibilità e finestre dipendono dalle capacità e dalle impostazioni del
desktop. Non disturbare e notifiche disabilitate non vengono aggirati.
`--test-mode` identifica i collaudi con finestra rossa ed etichetta TEST CODEX:

```bash
suona --start --test-mode --theme=INFO --count=1 --message="Prova di Suona"
```

Il servizio sopravvive al terminale, **non al logout desktop o al riavvio**.
Non viene avviato automaticamente al boot.

### Storico dei messaggi

`suona --history` mostra gli ultimi due avvisi, dal più recente, con data, ora,
tema e testo completo. `suona --history=10` (anche `--history 10`) ne mostra dieci;
si può richiedere qualsiasi numero da 1 a 100, anche con servizio spento.

Nel popup la sezione **Ultimi messaggi** mostra inizialmente due avvisi; il
selettore consente di passare a 10, 20, 30… fino a 100. Il testo è selezionabile,
va a capo e dispone di scorrimento. Si può richiudere la sezione.

Sono conservati al massimo 100 avvisi, uno per avvio effettivo del servizio:
le ripetizioni sonore, lo snooze e gli start su un servizio già attivo non
duplicano il messaggio. Le prove sono etichettate TEST CODEX. Il singolo `--test`
in primo piano non viene registrato.

Lo storico è locale, nella directory privata `~/.local/state/suona` (oppure
`$XDG_STATE_HOME/suona`), e sopravvive a stop, logout e riavvio. Non viene
pubblicato su GitHub. La raccolta inizia con questo aggiornamento: gli avvisi
precedenti non vengono ricostruiti.

## Sviluppo e verifiche

```bash
bash -n suona install.sh setup.sh
python3 -B test_voice_profiles.py  # silenzioso, senza desktop o modelli
python3 -B test_i18n.py            # lingue, cataloghi, help e voci predefinite
python3 -B test_history.py         # silenzioso, usa solo uno storico temporaneo
python3 -B test_distribution.py   # silenzioso, checkout e catalogo sorgente
```

Gli altri `test_*.py` sono collaudi di integrazione: richiedono installazione e
sessione desktop, possono riprodurre audio e avviare/arrestare Suona. Eseguirli
soltanto senza avvisi operativi in corso. `verify_detached.py` verifica il distacco
dal processo chiamante. I report di esecuzione restano locali.

`generate_alarms.py` rigenera le melodie usando la libreria standard Python.
`calibrate_voices.py` propone profili e confronti; non sovrascrive i profili attivi
già approvati. La qualità percepita va verificata all'ascolto.

Per diagnosi: `journalctl --user -u suona.service`. Installazione in
`~/.local/bin`, `~/.local/lib/suona`, `~/.local/share/suona` e
`~/.config/systemd/user/suona.service`; configurazione in `~/.config/suona`, stato
temporaneo in `$XDG_RUNTIME_DIR`. Nessuna integrazione con framework applicativi.

Il repository esclude ambienti virtuali, modelli, audio generato, backup,
configurazioni personali, istruzioni degli agenti e registrazioni dei collaudi.

## Licenza

Il codice e i generatori originali di Suona sono disponibili con [licenza MIT](LICENSE):
utilizzo, modifica e redistribuzione sono consentiti a tutti, anche per scopi
commerciali, conservando l'avviso di licenza. Le dipendenze e i modelli vocali
esterni mantengono le rispettive licenze: vedere [THIRD_PARTY.md](THIRD_PARTY.md).
