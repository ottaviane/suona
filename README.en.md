# Suona

[Italiano](README.md) · **English** · [Français](README.fr.md)

Version **0.3.1** · [Changelog](CHANGELOG.en.md)

Sound and voice reminders for the Ubuntu desktop. A small Bash/Python utility
that starts an independent **systemd user service**, immediately returns control
to the caller and keeps running after the terminal or agent exits.

- 84 original melodies: 12 per theme, with distinct rhythms, timbres and chords.
- Optional playback count, configurable interval and temporary snooze.
- Desktop notification with stop/snooze actions; full-message window with
  remaining playbacks and estimated time until closing.
- Offline Piper speech: seven Italian voices, one English voice and one French voice.
- Persistent history of the latest 100 messages; two shown by default.
- Single instance; stopping Suona only stops its own service.

## Requirements

Ubuntu desktop with Python **3.12 or later** (for example Ubuntu 24.04), Bash,
user systemd, a session D-Bus and PulseAudio/PipeWire audio. The worker uses system
Python with PyGObject, Gio and GTK 3; Piper runs in a separate virtual environment.
FFmpeg prepares the speech samples.

If system dependencies are missing, install them once:

```bash
sudo apt install git python3 python3-venv python3-gi gir1.2-gtk-3.0 ffmpeg pulseaudio-utils util-linux
```

Setup needs Internet access to download Piper and voice models, and several
hundred MB of free space. **Runtime is offline and requires no sudo.** Voice
models are external resources: see [third-party notes](THIRD_PARTY.en.md).

## Installation

```bash
git clone https://github.com/ottaviane/suona.git
cd suona
SUONA_LANG=en ./setup.sh
SUONA_LANG=en ./install.sh
~/.local/bin/suona --lang=en --help
```

`setup.sh` creates `.venv-voice`, downloads ONNX models/configurations and generates
WAV files without playing them. `install.sh` copies the executable, modules,
assets, translations and user unit; it neither starts the service nor enables it
at boot. Stop any active reminder with `suona --stop` before installing.

Add `~/.local/bin` to PATH if needed. Keep the clone directory: custom speech uses
its Piper environment and models. After moving it, rerun `./install.sh` to update
the registered local paths.

## Usage

```bash
suona --lang=en --start                          # now, then every 20 seconds
suona --lang=en --start --interval=30 --count=3 --theme=SUCCESS
suona --lang=en --start --count=1 --theme=ERROR.3 --message="Import failed"
suona --lang=en --snooze=60
suona --lang=en --status
suona --lang=en --stop
suona --lang=en --help
suona --version
suona --lang=en --history                        # latest two messages
suona --lang=en --history=20                     # latest twenty, maximum 100
```

`--count=N` (also `--times N`) stops after N complete playbacks. The interval is
measured between playback starts; playbacks never overlap. `--snooze=N` pauses
upcoming signals and preserves the count. A sequence already playing may finish
during snooze. Without a count, reminders continue until stopped explicitly.

Starting an active service keeps its current settings and snooze. To change
them, use `--stop`, then a new `--start`.

### Languages

Use `--lang=it`, `--lang=en` or `--lang=fr` (also `--lang fr`) with any command.
Otherwise Suona checks `SUONA_LANG`, the saved preference, then `LC_ALL`,
`LC_MESSAGES` and `LANG`. The default is therefore the system language; an unset
or unsupported locale falls back to English.

```bash
suona --set-language=FR       # save French for future commands/new service starts
suona --set-language=EN       # save English
suona --set-language=IT       # save Italian
suona --set-language=auto     # restore system language, English fallback
```

Codes are case-insensitive; `--set-language FR` also works. The private choice is
stored in `~/.config/suona/preferred-language` and survives reboot. `--lang=en`
overrides one command without changing it. Saving a preference neither starts
Suona nor changes a reminder already running. Help, CLI messages/errors, catalog,
popup and buttons are translated. Options, theme IDs and voice names stay the same.

The service retains the language chosen at startup. Default voices: PAOLA for
Italian, LESSAC for American English, SIWIS for French. An explicit `--voce`
overrides the language default. Theme phrases follow the voice's language.
Custom messages and previously stored history are never automatically translated.
The seven approved Italian profiles are unchanged; Lessac and Siwis use their
original model settings. Setup/install scripts use the same locale/environment
selection, for example `SUONA_LANG=en ./install.sh`.

### Themes and catalog

`SUCCESS`, `ERROR`, `WARNING`, `ALARM`, `INFO`, `QUESTION`, `WAIT`.

`--theme=ERROR` chooses randomly among twelve melodies, avoiding consecutive
repeats. `--theme=ERROR.3` always selects the third. `--alarm=N` selects global ID
1–84; `--alarm=0` chooses across all themes. Explicit `--alarm` overrides `--theme`.
All melody/chord pitches belong to the C-major pitch collection.

```bash
suona --lang=en --catalog
suona --lang=en --test --theme=SUCCESS.1      # one foreground audio test
suona --lang=en --demo --theme=ERROR         # sequential background show
```

### Speech

```bash
suona --lang=en --start --count=1 --theme=QUESTION \
  --vocal --speak-message --message="Your confirmation is required to continue."
```

`--vocal` adds the theme phrase after the melody. `--speak-message` reads the
explicit, nonblank `--message`. Together they play the melody, theme phrase,
then custom text. Speech is generated once per start and reused.

`--voce=NAME` selects PAOLA, SERENA, UGO, MIRO, GIORGIO, DII, RICCARDO (Italian),
LESSAC (English) or SIWIS (French), case-insensitively. Selecting a voice alone
does not enable speech. Voice profiles in `voice-profiles.json` are shared by
custom messages and theme phrases. Private overrides can be placed in
`~/.config/suona/voice-profiles.json` and are not distributed. After editing a
profile, regenerate that voice's phrases and reinstall:

```bash
.venv-voice/bin/python -B generate_vocals.py --voce=LESSAC
./install.sh
```

### Desktop notifications

**Stop sound notification** and **Snooze for 60 seconds** actions are handled by
the service even after the terminal exits. Stop only affects Suona. The full
message window wraps and scrolls long text; GNOME may truncate its native banner
and controls the banner background color.

Actions and visibility depend on the desktop and its settings. Do Not Disturb
and disabled notifications are respected. `--test-mode` marks tests with a red
window, TEST CODEX label and red test icon:

```bash
suona --lang=en --start --test-mode --theme=INFO --count=1 --message="Suona test"
```

The service survives terminal closure, **not desktop logout or reboot**. It does
not start automatically at boot.

### Message history

`--history` displays the latest two messages with timestamp, theme and full text,
newest first. `--history=10` or `--history 10` requests ten; any number from 1 to
100 is accepted, even when the service is stopped. The popup's **Recent messages**
section offers 2, 10, 20…100 messages with selectable, wrapped, scrolling text.

At most 100 messages are retained, one per actual service start. Audio repeats,
snooze and redundant starts do not duplicate entries. Tests are marked TEST CODEX;
foreground `--test` is not recorded. History is private and local in
`~/.local/state/suona` or `$XDG_STATE_HOME/suona`, survives stops/logout/reboot and
is never published. Collection began with version 0.2.0; older messages are not
reconstructed.

## Development and verification

```bash
bash -n suona install.sh setup.sh
SUONA_LANG=it python3 -B test_voice_profiles.py
python3 -B test_i18n.py
SUONA_LANG=it python3 -B test_history.py
SUONA_LANG=it python3 -B test_distribution.py
```

These checks are silent: they require no desktop, voice models or audio playback.
Other `test_*.py` files are desktop integration checks and may play audio or
start/stop the installed service; run them only without operational reminders.
`verify_detached.py` audits separation from the caller. Test reports remain local.

`generate_alarms.py` regenerates melodies with Python's standard library.
`calibrate_voices.py` proposes profiles and A/B comparisons without overwriting
approved active profiles. Perceived voice quality still requires listening.

Diagnostics: `journalctl --user -u suona.service`. Files are installed under
`~/.local/bin`, `~/.local/lib/suona`, `~/.local/share/suona` and
`~/.config/systemd/user/suona.service`. Configuration is in `~/.config/suona`;
temporary state is in `$XDG_RUNTIME_DIR`. No application framework is required.

The repository excludes virtual environments, models, generated audio, backups,
private settings, agent instructions and local test recordings/history.

## License

Original Suona code and melody generators use the [MIT license](LICENSE).
Anyone may use, modify and redistribute them, including commercially, while
retaining the license notice. External dependencies/models keep their own
licenses; see [THIRD_PARTY.en.md](THIRD_PARTY.en.md).
