# Changelog

[Italiano](CHANGELOG.md) · **English** · [Français](CHANGELOG.fr.md)

## 0.3.1 — 2026-12-15

- System language by default; English fallback for unset or unsupported locales.
- `--set-language=IT|EN|FR` saves the choice; `--set-language=auto` removes it.
- `--lang` remains a temporary override. Updated help and documentation in all three languages.

## 0.3.0 — 2026-12-15

- Italian, English and French help, CLI messages/errors, popup, buttons and catalog.
- `--lang=it|en|fr`, locale detection and language retention in the user service.
- Native LESSAC (American English) and SIWIS (French) voices with offline theme
  phrases and custom speech. Approved Italian profiles are unchanged.
- README, changelog and third-party notes in all three languages.
- Custom messages and history retain their original text.

## 0.2.0 — 2026-12-15

- Private persistent history of the latest 100 messages, without duplicates from
  audio repetitions or redundant starts on an active service.
- `suona --history` shows the latest two; `--history=N` and `--history N` request
  1–100 messages, including when the service is stopped.
- Popup section with full text, scrolling and a 2, 10, 20…100 selector.
- Atomic writes, interprocess locking and private storage; tests are marked TEST CODEX.

## 0.1.0 — 2026-12-15

First public release of Suona.

- Independent systemd user reminders with a single instance, scoped stop,
  configurable interval, finite count and snooze.
- 84 original melodies in seven themes, random/indexed selection, full catalog
  and sequential demo.
- Desktop notifications with Stop/Snooze actions and a full-message window,
  remaining count and estimated time until closing.
- Local Piper speech: seven Italian voices with approved profiles, theme phrases
  and custom message reading.
- Setup/install from a clone without redistributing models, generated audio or
  private settings.
- `suona --version`, documentation and MIT license.

Requires an Ubuntu desktop session; no boot startup or guaranteed persistence
after logout. Notification visibility/actions depend on the desktop. External
voice models retain their own licenses.
