"""Curses observation and explicit guarded eject for a traveling Mac's buffer."""
from __future__ import annotations

import curses
import sqlite3
import time
from datetime import datetime


def _format_mount(value):
    return {'mounted': 'Mounted', 'unmounted': 'Not mounted'}.get(value, 'Unknown')


def _format_tunnel(value):
    return {'up': 'UP', 'down': 'DOWN'}.get(value, 'Unknown')


def _format_scan(last_scan):
    if last_scan == '':
        return 'OK'
    if not last_scan:
        return 'Pending'
    return last_scan


def _format_agent_line(status):
    progress = status.get('agent_progress')
    snapshot = status.get('active_snapshot')
    if status.get('lock_busy'):
        if progress and progress.get('stage'):
            stage = progress['stage']
            name = progress.get('file')
            return f'Active — {stage}' + (f' ({name})' if name else '')
        if snapshot:
            return f"Active — copying ({snapshot['bytes'] / 1024**2:.1f} MiB)"
        return 'Active — background agent running'
    if status.get('pending', 0) > 0:
        return 'Idle — waiting to retry pending uploads'
    return 'Idle'


def _activity_lines(status):
    progress = status.get('agent_progress')
    if status.get('lock_busy') and progress and progress.get('stage'):
        stage = progress['stage']
        if stage in ('Copying', 'Uploading', 'Waiting for receipt'):
            done = progress.get('done', 0)
            total = progress.get('total', 0)
            fraction = min(1, max(0, done / total)) if total else 0
            filled = int(20 * fraction)
            name = progress.get('file') or 'recording'
            suffix = ''
            if progress.get('index') and progress.get('count'):
                suffix = f" | file {progress['index']}/{progress['count']}"
            return [
                f"{stage}: {name}{suffix} (measured)",
                '[' + '#' * filled + '-' * (20 - filled) +
                f'] {fraction:.0%} | {done:,}/{total:,} bytes confirmed',
            ]
        return [stage, '']
    snapshot = status.get('active_snapshot')
    if snapshot:
        mib = snapshot['bytes'] / 1024**2
        rate = snapshot.get('rate_bps')
        rate_text = f', {rate / 1024**2:.1f} MiB/s' if rate and rate > 0 else ''
        return [f"Copying snapshot: {snapshot['name']}/audio.mp3",
                f'{mib:.1f} MiB written{rate_text}']
    if status.get('upload'):
        return _upload_lines(status['upload'])
    return ['Idle — no active copy or upload', '']


def _event_entries(status):
    events = status.get('events')
    if events is not None:
        return list(events)
    fallback = []
    if status.get('last_success'):
        fallback.append({**status['last_success'], 'outcome': 'success'})
    if status.get('last_failure'):
        fallback.append({**status['last_failure'], 'outcome': 'failure'})
    fallback.sort(key=lambda item: item.get('at', ''), reverse=True)
    return fallback


def _format_event_line(event):
    at = event.get('at')
    if at:
        local = datetime.fromisoformat(at).astimezone()
        now_local = datetime.now().astimezone()
        fmt = '%H:%M:%S' if local.date() == now_local.date() else '%Y-%m-%d %H:%M'
        stamp = local.strftime(fmt)
    else:
        stamp = 'unknown'
    badge = 'OK ' if event.get('outcome') == 'success' else 'ERR'
    return f"{stamp}  {badge}  {event.get('activity', '')}"


def render_status(status, width, height):
    if width <= 0 or height <= 0:
        return []
    buffered = status.get('buffered', 0)
    received = status.get('received', 0)
    filled = min(20, int(20 * received / buffered)) if buffered else 0
    header_right = 'Updated ' + datetime.now().strftime('%H:%M:%S') + ' (2s)'
    env_line = (
        f"Recorder: {_format_mount(status.get('mount'))}    "
        f"Tunnel: {_format_tunnel(status.get('tunnel'))}    "
        f"Scan: {_format_scan(status.get('last_scan'))}"
    )
    agent_line = 'Agent: ' + _format_agent_line(status)
    lines = [
        f'LOGBOOK | Remote Recorder | {header_right}',
        env_line,
        status.get('message') or agent_line,
        '',
        'QUEUE',
        f"Buffered: {buffered}    Received: {received}    Pending: {status.get('pending', 0)}    Retries: {status.get('retries', 0)}",
        '[' + '#' * filled + '-' * (20 - filled) + f'] {received}/{buffered} receipts    Waiting: {status.get("pending_bytes", 0) / 1024**2:.1f} MiB',
        'Receipt = delivery to mimir, not transcription or publication.',
        '',
        'CURRENT ACTIVITY',
    ]
    if status.get('state') == 'not_started':
        lines[5] = 'No recordings buffered yet'
        lines[6] = ''
    elif status.get('state') == 'unavailable':
        lines[5] = 'Buffer unavailable; retrying automatically.'
        lines[6] = ''
    lines.extend(_activity_lines(status))
    if status.get('failure'):
        lines.extend(['', 'UPLOAD ERROR', status['failure']])
    lines.extend(['', 'RECENT EVENTS (successes & errors)'])
    entries = _event_entries(status)
    if entries:
        for entry in entries[:6]:
            lines.append(_format_event_line(entry))
    else:
        lines.append('Not recorded')
    # Reserve the last line for controls, even in a very small terminal.
    controls = '[q] quit | [e] eject | [r] refresh | Esc / Ctrl-C'
    return [line[:width] for line in lines[:height - 1] + [controls]]


def _upload_lines(upload):
    stage = upload['stage']
    if stage in ('Uploading', 'Waiting for receipt'):
        done, total = upload['done'], upload['total']
        fraction = min(1, max(0, done / total)) if total else 0
        filled = int(20 * fraction)
        name = upload.get('file')
        prefix = f'{stage}: {name}' if name else stage
        return [prefix + ' | current recording (measured)',
                '[' + '#' * filled + '-' * (20 - filled) +
                f'] {fraction:.0%} | {done:,}/{total:,} bytes confirmed']
    if upload.get('next_attempt') is not None:
        seconds = max(0, int(upload['next_attempt'] - time.time()))
        stage += f' | next attempt in {seconds}s'
    return [stage, '']


def _activity_text(activity):
    if not activity:
        return 'Not recorded'
    stamp = datetime.fromisoformat(activity['at']).astimezone().strftime('%Y-%m-%d %H:%M:%S %Z')
    return stamp + ' | ' + activity['activity']


def run_watch(provider, ejector=None):
    def dashboard(screen):
        try:
            curses.curs_set(0)
        except curses.error:
            pass
        screen.keypad(True)
        screen.timeout(2000)
        message = None
        prev_snap = None
        while True:
            try:
                status = provider()
            except (OSError, ValueError, sqlite3.Error):
                status = {'state': 'unavailable'}
            snap = status.get('active_snapshot')
            now_mono = time.monotonic()
            if snap and isinstance(snap, dict):
                if prev_snap and prev_snap[0] == snap.get('name') and now_mono > prev_snap[2]:
                    delta = snap.get('bytes', 0) - prev_snap[1]
                    rate = delta / (now_mono - prev_snap[2]) if delta >= 0 else 0
                    snap = {**snap, 'rate_bps': rate}
                    status = {**status, 'active_snapshot': snap}
                prev_snap = (snap.get('name'), snap.get('bytes', 0), now_mono)
            else:
                prev_snap = None
            status = {**status, 'message': message}
            height, width = screen.getmaxyx()
            screen.erase()
            for row, line in enumerate(render_status(status, max(0, width - 1), height)):
                try:
                    screen.addnstr(row, 0, line, max(0, width - 1))
                except curses.error:
                    pass  # A resize can race drawing; redraw using the next dimensions.
            screen.refresh()
            key = screen.getch()
            if key in (ord('q'), ord('Q'), 27):
                return
            if key in (ord('e'), ord('E')):
                if ejector is None:
                    message = 'Eject unavailable in this view.'
                    continue
                try:
                    screen.addnstr(min(2, max(0, height - 1)), 0,
                                   'Verifying local copies before eject...', max(0, width - 1))
                    screen.refresh()
                except curses.error:
                    pass
                _, message = ejector()
            # Timeout, refresh key and KEY_RESIZE all redraw a fresh snapshot.
    try:
        curses.wrapper(dashboard)
    except KeyboardInterrupt:
        return
    except curses.error as error:
        raise ValueError('Cannot initialize terminal; use --once or --ui compact.') from error
