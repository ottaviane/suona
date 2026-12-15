#!/usr/bin/env python3
"""Suona's service worker: audio scheduling and one persistent desktop connection."""
import argparse
import json
import math
import os
from pathlib import Path
from i18n import tr, language
import shutil
import signal
import subprocess
import sys
import time

from alarms import choose_alarm, demo_ids, load_library, play_command, selection_ids, vocal_duration, with_vocal
from voice_catalog import DEFAULT_VOICE, normalize_voice
from theme_profiles import DEFAULT_THEME, THEMES

import gi

gi.require_version('Gio', '2.0')
from gi.repository import Gio, GLib

DEST = 'org.freedesktop.Notifications'
OBJECT = '/org/freedesktop/Notifications'


def clock():
    # Same clock as /proc/uptime, including standby, used by Bash --snooze.
    return time.clock_gettime(time.CLOCK_BOOTTIME)


class Worker:
    def __init__(self, interval, count):
        self.interval, self.count = interval, count
        self.state = Path(os.environ.get('XDG_RUNTIME_DIR', f'/run/user/{os.getuid()}')) / 'suona'
        self.config = Path.home() / '.config/suona'
        self.executable = str(Path.home() / '.local/bin/suona')
        self.library = load_library()
        self.alarm_requested = int((self.config / 'alarm').read_text()) if (self.config / 'alarm').exists() else 1
        self.selection = (self.config / 'selection').read_text().strip() if (self.config / 'selection').exists() else 'alarm'
        self.theme_requested = (self.config / 'theme').read_text().strip() if (self.config / 'theme').exists() else DEFAULT_THEME
        self.theme_explicit = (self.config / 'theme-explicit').read_text().strip() == '1' if (self.config / 'theme-explicit').exists() else False
        self.mode = (self.config / 'mode').read_text().strip() if (self.config / 'mode').exists() else 'normal'
        if (self.alarm_requested not in range(85) or self.mode not in ('normal', 'demo')
                or self.selection not in ('alarm', 'theme') or self.theme_requested.split('.')[0] not in THEMES):
            raise ValueError(tr('configurazione suonerie non valida'))
        self.selection_number = self.alarm_requested if self.selection == 'alarm' else None
        self.candidates = selection_ids(self.library, self.selection_number, self.theme_requested)
        self.demo_order = demo_ids(self.library, self.theme_requested if self.theme_explicit else None)
        if self.mode == 'demo':
            self.count = len(self.demo_order)
        self.generic_vocal = (self.config / 'vocal').exists() and (self.config / 'vocal').read_text().strip() == '1'
        self.speak_message = (self.config / 'speak-message').exists() and (self.config / 'speak-message').read_text().strip() == '1'
        self.vocal = self.generic_vocal or self.speak_message
        self.voice=normalize_voice((self.config/'voice').read_text().strip() if (self.config/'voice').exists() else DEFAULT_VOICE)
        self.speech_path = None
        self.demo_gap = .6
        self.current_alarm = None
        self.duration = self.library[1].duration
        self.message = 'utility suona in esecuzione'
        if (self.config / 'message').exists():
            self.message = (self.config / 'message').read_text()
        if self.speak_message:
            from speech import prepare_message
            self.speech_path = prepare_message(self.message, self.state/'spoken-message.wav', self.voice)
        self.players = [path for name in ('paplay', 'pw-play') if (path := shutil.which(name))]
        if not self.players:
            raise RuntimeError(tr('nessun lettore audio disponibile (paplay/pw-play)'))
        self.test_mode = (self.config/'test-mode').exists() and (self.config/'test-mode').read_text().strip() == '1'
        self.view = None
        self.loop = GLib.MainLoop()
        self.connection = None
        self.notification_id = 0
        self.actions = False
        self.dismissed = False
        self.closing = False
        self.notification_failed = False
        self.body = None
        self.status = None
        self.audio = None
        self.player_index = 0
        self.audio_end = 0
        self.emitted = self.completed = 0
        self.next = 0
        self.paused = False
        self.until = 0
        self.result = 0
        self.control_children = []

    def log(self, message):
        print(message, flush=True)

    def call(self, method, parameters, reply_type=None):
        return self.connection.call_sync(
            DEST, OBJECT, DEST, method, parameters, reply_type,
            Gio.DBusCallFlags.NONE, 2000, None)

    def connect_notifications(self):
        try:
            self.connection = Gio.bus_get_sync(Gio.BusType.SESSION, None)
            caps = self.call('GetCapabilities', None).unpack()[0]
            self.actions = 'actions' in caps
            if not self.actions:
                self.log(tr('Limite desktop: il server notifiche non supporta i pulsanti.'))
            for name in ('ActionInvoked', 'NotificationClosed'):
                self.connection.signal_subscribe(
                    DEST, DEST, name, OBJECT, None, Gio.DBusSignalFlags.NONE,
                    self.on_notification_signal)
        except GLib.Error as error:
            self.connection = None
            self.log(tr('Limite desktop: notifica non disponibile: {_0}', _0=error.message))

    def on_notification_signal(self, connection, sender, path, interface, name, parameters):
        values = parameters.unpack()
        if values[0] != self.notification_id or self.closing:
            return
        if name == 'NotificationClosed':
            # Respect a user's dismissal instead of reopening the banner every second.
            self.dismissed = True
            return
        if values[1] in ('default', 'details'):
            if self.view:self.view.show()
            return
        if values[1] in ('stop', 'snooze'):
            option = '--stop' if values[1] == 'stop' else '--snooze=60'
            # Run the existing CLI. This remains inside the existing service cgroup.
            self.control_children.append(subprocess.Popen([self.executable, option]))

    def start_player(self):
        self.audio = subprocess.Popen(
            play_command(self.players[self.player_index], self.current_alarm),
            stdin=subprocess.DEVNULL)
        self.audio_end = clock() + self.duration

    def select_alarm(self):
        if self.mode == 'demo':
            self.current_alarm = self.library[self.demo_order[self.emitted]]
        else:
            previous = self.current_alarm.id if self.current_alarm else None
            self.current_alarm = choose_alarm(self.library, self.selection_number, previous, self.theme_requested)
        if self.vocal:
            self.current_alarm = with_vocal(self.current_alarm, self.state / 'vocal-sequence.wav', self.speech_path, self.generic_vocal, self.voice)
        self.duration = self.current_alarm.duration

    def estimate_end(self, now):
        pending = self.count - self.emitted
        if not pending:
            return max(now + .1, self.audio_end)
        first = self.until if self.paused else self.next
        first = max(now, first, self.audio_end if self.audio else now)
        if self.mode == 'demo':
            if self.audio:
                first = max(first, self.audio_end + self.demo_gap)
            durations = [self.library[number].duration + (vocal_duration(self.library[number], self.speech_path, self.generic_vocal, self.voice) if self.vocal else 0) for number in self.demo_order[self.emitted:]]
            return first + sum(durations) + (pending - 1) * self.demo_gap
        # Use the selected theme's durations, or all durations for explicit --alarm=0.
        candidates = [self.library[number] for number in self.candidates]
        durations = [alarm.duration + (vocal_duration(alarm, self.speech_path, self.generic_vocal, self.voice) if self.vocal else 0) for alarm in candidates]
        duration = sum(durations) / len(durations)
        step = sum(max(self.interval, duration) for duration in durations) / len(durations)
        return first + (pending - 1) * step + duration

    def read_snooze(self):
        try:
            value = (self.state / 'snooze').read_text().strip()
            return int(value) / 100 if value.isascii() and value.isdigit() and len(value) <= 12 else 0
        except FileNotFoundError:
            return 0

    def display_status(self, now):
        remaining = self.count - self.completed if self.count else None
        eta = None
        if self.count:
            eta = max(0, math.ceil(self.estimate_end(now) - now))
        if self.paused:
            detail = tr('Pausa: {_0} s', _0=max(0, math.ceil(self.until - now)))
        elif self.audio:
            detail = tr('Melodia e messaggio vocale') if self.vocal else tr('Melodia in riproduzione')
        else:
            detail = tr('Prossimo segnale tra: {_0} s', _0=max(0, math.ceil(self.next - now)))
        if self.count:
            body = (tr('Chiusura totale tra: {_0} s (stima)\nRiproduzioni rimanenti: {_1} di {_2}\n{_3}', _0=eta, _1=remaining, _2=self.count, _3=detail))
        else:
            body = tr('Chiusura automatica: non prevista\nRiproduzioni rimanenti: illimitate\n{_0}', _0=detail)
        label = (tr('Suoneria {_0}/84 · {_1}', _0=self.current_alarm.id, _1=self.current_alarm.name)
                 if self.current_alarm else tr('Suoneria: in attesa di riproduzione'))
        effective_theme = self.current_alarm.theme if self.current_alarm else self.theme_requested
        theme_index = (selection_ids(self.library, theme=effective_theme).index(self.current_alarm.id) + 1) if self.current_alarm else None
        label = tr('Tema {_0} · {_1}', _0=effective_theme, _1=label)
        if theme_index:
            label += f' [{effective_theme}.{theme_index}]'
        if self.mode == 'demo':
            label = f'Demo · {label}'
        elif self.selection == 'alarm' and self.alarm_requested == 0:
            label = f'{label} '+tr('(casuale)')
        elif self.selection == 'theme':
            label = f'{label} '+tr('(dal tema)')
        if self.vocal:label += tr(' · Voce {_0}', _0=self.voice)
        body = f'{label}\n{body}'
        # Atomic snapshot also makes the UI's live values inspectable without D-Bus calls.
        status = {
            'message': self.message, 'body': body, 'count': self.count, 'language': language(),
            'completed': self.completed, 'remaining': remaining, 'seconds_remaining': eta,
            'paused': self.paused,
            'alarm': self.current_alarm.id if self.current_alarm else None,
            'alarm_name': self.current_alarm.name if self.current_alarm else None,
            'alarm_requested': self.alarm_requested, 'mode': self.mode,
            'theme': effective_theme, 'theme_requested': self.theme_requested, 'theme_index': theme_index,
            'voice':self.voice, 'test_mode': self.test_mode, 'selection': self.selection, 'vocal': self.vocal, 'speak_message': self.speak_message,
            'timbre': self.current_alarm.timbre if self.current_alarm else None,
        }
        if status != self.status:
            temporary = self.state / '.status.tmp'
            temporary.write_text(json.dumps(status, ensure_ascii=False))
            temporary.replace(self.state / 'status.json')
            self.status = status
        if self.view:self.view.update(body)
        if not self.connection or self.dismissed or body == self.body:
            return
        actions = ['details', tr('Mostra messaggio completo'), 'stop', tr('Ferma notifica acustica'), 'snooze', tr('Pausa 60 secondi')] if self.actions else []
        hints = {
            'suppress-sound': GLib.Variant('b', True),
            'resident': GLib.Variant('b', True),
            'urgency': GLib.Variant('y', 1),
        }
        try:
            result = self.call('Notify', GLib.Variant('(susssasa{sv}i)', (
                'suona', self.notification_id, str(Path.home()/'.local/share/suona/test-icon.svg') if self.test_mode else 'audio-volume-high', 'TEST CODEX · suona' if self.test_mode else tr('suona · Messaggio'),
                self.message + '\n\n' + body, actions, hints, 0)))
            self.notification_id = result.unpack()[0]
            (self.state / 'notification').write_text(f'{self.notification_id}\n')
            self.body = body
        except GLib.Error as error:
            if not self.notification_failed:
                self.log(tr('Limite desktop: aggiornamento notifica fallito: {_0}', _0=error.message))
            self.notification_failed = True

    def tick(self):
        try:
            now = clock()
            if self.audio is not None and self.audio.poll() is not None:
                result = self.audio.wait()
                self.audio = None
                if result:
                    self.player_index += 1
                    if self.player_index >= len(self.players):
                        raise RuntimeError(tr('riproduzione audio fallita (controllare uscita audio desktop)'))
                    self.start_player()
                else:
                    self.completed += 1
                    if self.count and self.completed >= self.count:
                        self.log(tr('Arresto automatico dopo {_0} segnali.', _0=self.completed))
                        self.loop.quit()
                        return GLib.SOURCE_REMOVE
                    if self.mode == 'demo':
                        self.next = now + self.demo_gap
            self.until = self.read_snooze()
            if self.until > now:
                self.paused = True
            else:
                if self.paused:
                    self.next = now
                    self.paused = False
                if not self.audio and now >= self.next:
                    self.player_index = 0
                    self.select_alarm()
                    self.start_player()
                    self.emitted += 1
                    self.next = now + self.interval if self.mode == 'normal' else now + self.duration + self.demo_gap
                    self.log(tr('Segnale: uptime_cs={time}',time=int(now*100)))
                    self.log(tr('Suoneria: {_0}/84 · {_1}', _0=self.current_alarm.id, _1=self.current_alarm.name))
                    self.log(tr('Tema: {_0} · {_1}', _0=self.current_alarm.theme, _1=self.current_alarm.timbre))
            self.control_children = [child for child in self.control_children if child.poll() is None]
            self.display_status(now)
            return GLib.SOURCE_CONTINUE
        except Exception as error:
            self.log(f'suona: {error}')
            self.result = 1
            self.loop.quit()
            return GLib.SOURCE_REMOVE

    def stop(self):
        self.loop.quit()
        return GLib.SOURCE_REMOVE

    def close(self):
        self.closing = True
        if self.view:self.view.close()
        if self.connection and self.notification_id:
            try:
                # GNOME requires the SAME connection used for Notify, including at auto-stop.
                self.call('CloseNotification', GLib.Variant('(u)', (self.notification_id,)))
                self.log(tr('Notifica chiusa: ID={id}',id=self.notification_id))
            except GLib.Error as error:
                self.log(tr('suona: chiusura notifica fallita: {_0}', _0=error.message))
        if self.audio and self.audio.poll() is None:
            self.audio.terminate()
            try:
                self.audio.wait(timeout=1)
            except subprocess.TimeoutExpired:
                self.audio.kill()
                self.audio.wait()

    def run(self):
        for signum in (signal.SIGTERM, signal.SIGINT):
            GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, signum, self.stop)
        self.log(tr('Avviato: intervallo {_0} s; limite {_1}', _0=self.interval, _1=self.count or tr('illimitato')))
        try:
            # Play first, without waiting for desktop discovery or notification creation.
            if not self.tick():
                return self.result
            try:
                from message_history import append_message
                append_message(self.message, self.current_alarm.theme, self.test_mode)
            except Exception as error:
                self.log(tr('suona: storico non disponibile: {_0}', _0=error))
            self.connect_notifications()
            try:
                from notification_view import NotificationView
                auto_show = Gio.Settings.new('org.gnome.desktop.notifications').get_boolean('show-banners')
                self.view = NotificationView(self.message, self.test_mode,
                    lambda option:self.control_children.append(subprocess.Popen([self.executable,option])), auto_show=auto_show)
            except Exception as error:
                self.log(tr('Limite desktop: finestra messaggio completo non disponibile: {_0}', _0=error))
            if not self.tick():
                return self.result
            GLib.timeout_add(100, self.tick)
            self.loop.run()
            return self.result
        finally:
            self.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--interval', type=int, required=True)
    parser.add_argument('--count', type=int, required=True)
    options = parser.parse_args()
    sys.exit(Worker(options.interval, options.count).run())
