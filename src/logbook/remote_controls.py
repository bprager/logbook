"""Local remote-agent observation and fail-closed, offline-safe recorder eject."""
from __future__ import annotations

import fcntl
import json
import socket
import sqlite3
import subprocess
import sys
import time
from contextlib import closing
from datetime import datetime
from urllib.parse import urlparse

from logbook.checksum import sha256_file
from logbook.remote_agent import _signature, record_activity, validate_volume


def _database(config):
    return sqlite3.connect((config.root / 'outbox.sqlite').resolve().as_uri() + '?mode=ro', uri=True)


def _mount_status(config):
    try:
        return 'mounted' if config.mount_path.exists() else 'unmounted'
    except OSError:
        return 'unknown'


def _tunnel_status(config):
    parsed = urlparse(config.server_url)
    host = parsed.hostname
    port = parsed.port or (443 if parsed.scheme == 'https' else 80)
    if not host:
        return 'unknown'
    try:
        with socket.create_connection((host, port), timeout=0.2):
            return 'up'
    except OSError:
        return 'down'


def _lock_busy(config):
    lock_path = config.root / 'agent.lock'
    if not lock_path.exists():
        return False
    try:
        with lock_path.open('a') as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                return False
            except BlockingIOError:
                return True
    except OSError:
        return False


def _read_agent_progress(config):
    path = config.root / 'agent-progress.json'
    try:
        if not path.exists():
            return None
        data = json.loads(path.read_text())
        return data if isinstance(data, dict) else None
    except (OSError, ValueError):
        return None


def _read_active_snapshot(config):
    spool = config.root / 'spool'
    try:
        if not spool.is_dir():
            return None
        latest = None
        for entry in spool.iterdir():
            if not entry.name.startswith('.snapshot-') or not entry.is_dir():
                continue
            audio = entry / 'audio.mp3'
            if audio.is_file():
                stat = audio.stat()
                if latest is None or stat.st_mtime > latest[0]:
                    latest = (stat.st_mtime, {'name': entry.name, 'bytes': stat.st_size})
        return latest[1] if latest else None
    except OSError:
        return None


def _read_events(db, last_success, last_failure, limit=8):
    try:
        rows = db.execute(
            'SELECT at, outcome, activity FROM events ORDER BY id DESC LIMIT ?', (limit,)
        ).fetchall()
        if rows:
            return [{'at': row[0], 'outcome': row[1], 'activity': row[2]} for row in rows]
    except sqlite3.Error:
        pass
    events = []
    if last_success:
        events.append({**last_success, 'outcome': 'success'})
    if last_failure:
        events.append({**last_failure, 'outcome': 'failure'})
    events.sort(key=lambda item: item.get('at', ''), reverse=True)
    return events[:limit]


def read_status(config):
    base = {
        'mount': _mount_status(config),
        'tunnel': _tunnel_status(config),
        'lock_busy': _lock_busy(config),
        'agent_progress': _read_agent_progress(config),
        'active_snapshot': _read_active_snapshot(config),
    }
    if not (config.root / 'outbox.sqlite').exists():
        return {'state': 'not_started', **base}
    with closing(_database(config)) as db:
        rows = db.execute('SELECT metadata,receipt,retries,failure FROM outbox').fetchall()
        scan = db.execute("SELECT value FROM agent_status WHERE key='scan'").fetchone()
        activity = dict(db.execute("SELECT key,value FROM agent_status WHERE key IN ('last_success','last_failure')"))
        last_success = json.loads(activity['last_success']) if 'last_success' in activity else None
        last_failure = json.loads(activity['last_failure']) if 'last_failure' in activity else None
        events = _read_events(db, last_success, last_failure)
    pending = [row for row in rows if row[1] is None]
    return {'state': 'buffered', 'buffered': len(rows), 'received': len(rows) - len(pending),
            'pending': len(pending),
            'pending_bytes': sum(json.loads(row[0])['size'] for row in pending),
            'retries': sum(row[2] for row in pending),
            'failure': next((row[3] for row in pending if row[3]), None),
            'last_scan': scan[0] if scan else None,
            'last_success': last_success,
            'last_failure': last_failure,
            'events': events,
            **base}


def watch(config, once=False, ui='curses'):
    from logbook.remote_upload_watch import WatchUploads

    if once:
        _print_status(read_status(config))
        return
    if ui == 'curses' and (not sys.stdin.isatty() or not sys.stdout.isatty()):
        raise ValueError('Interactive terminal required; use --once or --ui compact.')
    with WatchUploads(config) as uploads:
        def status():
            return {**read_status(config), 'upload': uploads.snapshot()}
        if ui == 'curses':
            from logbook.remote_tui import run_watch
            return run_watch(status, ejector=lambda: watch_eject(config))
        try:
            while True:
                _print_status(status())
                time.sleep(2)
        except KeyboardInterrupt:
            return


def _print_status(status):
    detail = ' | '.join(f'{key.replace("_", " ")}: {value}' for key, value in status.items())
    print(datetime.now().isoformat(timespec='seconds'), detail, flush=True)


def _sources(folder):
    return sorted(path for path in folder.iterdir()
                  if not path.name.startswith('.') and path.suffix.lower() == '.mp3')


def eject(config):
    # Hold the same lock as the signed agent throughout verification and unmount.
    # No snapshot or receipt is created by this command, and no upload is required.
    with (config.root / 'agent.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        folder = validate_volume(config)
        sources = _sources(folder)
        signatures = {}
        with closing(_database(config)) as db:
            for source in sources:
                if source.is_symlink() or not source.is_file():
                    raise ValueError('recording is not a regular file; refusing eject')
                signatures[source] = _signature(source.stat())
                digest = sha256_file(source)
                row = db.execute('SELECT metadata FROM outbox WHERE checksum=?', (digest,)).fetchone()
                audio = config.root / 'spool' / digest / 'audio.mp3'
                if (not row or audio.is_symlink() or not audio.is_file() or
                        audio.stat().st_size != json.loads(row[0])['size'] or
                        sha256_file(audio) != digest):
                    raise ValueError('recording not safely buffered; wait for the agent and retry')
        if (_sources(folder) != sources or any(path.is_symlink() or _signature(path.stat()) != signature
                                               for path, signature in signatures.items())):
            raise ValueError('recorder changed during verification; retry')
        validate_volume(config)
        subprocess.run(['/usr/sbin/diskutil', 'eject', str(config.mount_path)],
                       check=True, timeout=30, capture_output=True)
        return len(sources)


def watch_eject(config):
    try:
        count = eject(config)
        ok, message = True, f'Ejected: {count} recording(s) verified locally.'
    except BlockingIOError:
        ok, message = False, 'Eject blocked: agent busy; wait and retry.'
    except ValueError:
        ok, message = False, 'Eject blocked: verify recorder identity and complete local copies.'
    except (OSError, sqlite3.Error, subprocess.SubprocessError):
        ok, message = False, 'Eject blocked: recorder or storage unavailable; check access and retry.'
    # Persist the outcome of this explicit operator action.
    try:
        with closing(sqlite3.connect((config.root / 'outbox.sqlite').resolve().as_uri() + '?mode=rw', uri=True)) as db:
            with db:
                record_activity(db, 'success' if ok else 'failure',
                                'Recorder ejected' if ok else 'Eject blocked')
    except (OSError, sqlite3.Error):
        message += ' Activity time could not be saved.'
    return ok, message
