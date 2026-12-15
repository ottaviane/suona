"""Private, bounded message history; independent of the desktop and audio."""
from contextlib import contextmanager
from datetime import datetime
import fcntl
import json
import os
from pathlib import Path
from i18n import tr, language
import stat
import sys
import tempfile

MAX_MESSAGES = 100

def directory():
    base = os.environ.get('XDG_STATE_HOME')
    return (Path(base) if base and Path(base).is_absolute() else Path.home()/'.local/state')/'suona'

@contextmanager
def locked():
    root = directory()
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    info = root.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid():
        raise ValueError(tr('directory storico non sicura'))
    root.chmod(0o700)
    fd = os.open(root/'history.lock', os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ValueError(tr('lock storico non valido'))
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield root/'history.json'
    finally:
        os.close(fd)

def read_records(path):
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        return []
    with os.fdopen(fd) as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise ValueError(tr('file storico non valido'))
        records = json.load(stream)
    if not isinstance(records, list) or len(records) > MAX_MESSAGES:
        raise ValueError(tr('storico non valido'))
    for row in records:
        if not isinstance(row, dict) or not all(isinstance(row.get(key), str) for key in ('timestamp','theme','message')):
            raise ValueError(tr('messaggio nello storico non valido'))
    return records

def append_message(message, theme, test_mode=False):
    with locked() as path:
        records = read_records(path)
        records.append({'timestamp': datetime.now().astimezone().isoformat(timespec='seconds'),
                        'theme': theme, 'message': message, 'test_mode': bool(test_mode), 'language': language()})
        fd, temporary = tempfile.mkstemp(prefix='.history-', dir=path.parent)
        try:
            with os.fdopen(fd, 'w') as stream:
                json.dump(records[-MAX_MESSAGES:], stream, ensure_ascii=False, indent=2)
                stream.write('\n')
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, path)
        finally:
            Path(temporary).unlink(missing_ok=True)

def latest(count=2):
    if isinstance(count, bool) or not isinstance(count, int) or not 1 <= count <= MAX_MESSAGES:
        raise ValueError(tr('numero messaggi: intero da 1 a 100'))
    with locked() as path:
        return list(reversed(read_records(path)[-count:]))

def format_messages(records):
    if not records:
        return tr('Nessun messaggio nello storico.')
    return '\n\n'.join(f"{row['timestamp']} · {row['theme']}" +
                       (' · TEST CODEX' if row.get('test_mode') else '') +
                       '\n' + row['message'] for row in records)

if __name__ == '__main__':
    try:
        print(format_messages(latest(int(sys.argv[1]) if len(sys.argv)>1 else 2)))
    except (ValueError, OSError) as error:
        print(tr('suona: storico non disponibile: {_0}', _0=error), file=sys.stderr)
        sys.exit(1)
