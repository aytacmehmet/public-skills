# SPDX-License-Identifier: GPL-3.0-only
"""Private preparation log and the sealed delivery reference derived from it.

The log keeps question IDs, times and the observed host model/effort. It never
keeps question or answer text, names, session IDs or conversation content.
"""
import json
import os
import subprocess
import uuid
from datetime import datetime, timezone
from pathlib import Path

import bv2 as b

KEY = 'preparation_log'
DOMAINS = ('BUSINESS', 'USER_EXPERIENCE', 'BUSINESS_DESIGN')
PLACEHOLDERS = {'OPEN-RELEASE'}
IDLE_SECONDS = 1800
TAIL_BYTES = 4 * 1024 * 1024
UNKNOWN = 'UNKNOWN'


def _now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def _seconds(start, end):
    return max(0, int((datetime.fromisoformat(end) - datetime.fromisoformat(start)).total_seconds()))


def _tail(path):
    with open(path, 'rb') as stream:
        size = stream.seek(0, os.SEEK_END)
        stream.seek(max(0, size - TAIL_BYTES))
        lines = stream.read().split(b'\n')
    return lines[1:] if size > TAIL_BYTES else lines


def _last(path, marker, pick):
    for line in reversed(_tail(path)):
        if marker not in line:
            continue
        try:
            found = pick(json.loads(line))
        except (ValueError, AttributeError, TypeError):
            continue
        if found:
            return found
    return None


def _claude(row):
    message = row.get('message') or {}
    model = message.get('model')
    if row.get('type') != 'assistant' or row.get('isSidechain') or not model or model.startswith('<'):
        return None
    return model, row.get('effort')


def _codex(row):
    payload = row.get('payload') or {}
    return (payload['model'], payload.get('effort')) if row.get('type') == 'turn_context' and payload.get('model') else None


def host(environ=None):
    """Read only model and effort from the active host session record."""
    environ = os.environ if environ is None else environ
    home = Path(environ.get('USERPROFILE') or environ.get('HOME') or Path.home())
    routes = (
        ('codex', environ.get('CODEX_THREAD_ID'), Path(environ.get('CODEX_HOME') or home / '.codex') / 'sessions',
         '*/*/*/rollout-*{}.jsonl', b'turn_context', _codex, None),
        ('claude-code', environ.get('CLAUDE_CODE_SESSION_ID'),
         Path(environ.get('CLAUDE_CONFIG_DIR') or home / '.claude') / 'projects',
         '*/{}.jsonl', b'"assistant"', _claude, environ.get('CLAUDE_EFFORT')),
    )
    for name, identity, root, pattern, marker, pick, effort in routes:
        if not identity:
            continue
        found = None
        try:
            identity = str(uuid.UUID(identity))
            for path in root.glob(pattern.format(identity)):
                found = _last(path, marker, pick)
                if found:
                    break
        except (ValueError, OSError):
            pass
        model, recorded = found or (None, None)
        return {'host': name, 'model': model or UNKNOWN, 'effort': recorded or effort or UNKNOWN,
                'source': 'SESSION_RECORD' if model and recorded else 'PARTIAL' if model or effort else UNKNOWN}
    return {'host': UNKNOWN, 'model': UNKNOWN, 'effort': UNKNOWN, 'source': UNKNOWN}


def _questions(control):
    for name in ('intake', 'decisions_gaps', 'open_questions'):
        for row in control.get(name) or []:
            if (isinstance(row, dict) and row.get('id') and row['id'] not in PLACEHOLDERS
                    and row.get('owner') != 'ABAP_DEVELOPER' and row.get('domain') in DOMAINS):
                yield row


def observe(doc, start=False, environ=None, now=None):
    data = doc.get('delivery')
    if not isinstance(data, dict) or not isinstance(data.get('control'), dict):
        return None
    control = data['control']
    now = now or _now()
    log = control.setdefault(KEY, {'version': 1, 'started_at': now, 'last_at': now, 'active_seconds': 0,
                                   'from_start': bool(start), 'questions': {}, 'hosts': []})
    gap = _seconds(log['last_at'], now)
    if gap <= IDLE_SECONDS:
        log['active_seconds'] += gap
    log['last_at'] = now
    for row in _questions(control):
        closed = row.get('status') == 'CLOSED'
        entry = log['questions'].setdefault(row['id'], {'seen_at': now, 'answered_at': None, 'recorded_closed': closed})
        if not closed:
            entry['answered_at'] = None
        elif not entry['answered_at']:
            entry['answered_at'] = now
    current = host(environ)
    for row in log['hosts']:
        if all(row[key] == current[key] for key in current):
            row['events'] += 1
            break
    else:
        log['hosts'].append({**current, 'events': 1})
    return log


def summary(doc):
    log = doc['delivery']['control'][KEY]
    rows = log['questions'].values()
    answers = sorted(row['answered_at'] for row in rows if row['answered_at'])
    return {
        'questions': {'total': len(rows), 'answered': len(answers), 'open': len(rows) - len(answers),
                      'recorded_closed': sum(row['recorded_closed'] for row in rows),
                      'answer_moments': len(set(answers))},
        'time': {'started_at': log['started_at'], 'first_answer_at': answers[0] if answers else None,
                 'last_answer_at': answers[-1] if answers else None, 'packaged_at': log['last_at'],
                 'active_seconds': log['active_seconds'], 'from_start': log['from_start']},
        'hosts': log['hosts'],
    }


def reference(doc, spec_sha256):
    observe(doc)
    meta = doc['delivery']['spec']['meta']
    version = json.loads((b.ROOT / 'metadata/agent-plugin.json').read_text(encoding='utf-8'))['version']
    payload = {'v': 1, 'id': str(uuid.uuid4()), 'release': version, 'development_id': meta['development_id'],
               'handoff_version': meta['handoff_version'], 'spec_sha256': spec_sha256, **summary(doc)}
    result = subprocess.run([os.environ.get('BY_NODE', 'node'), str(b.ROOT / 'scripts/reference.mjs')],
                            input=json.dumps(payload, separators=(',', ':')), text=True, encoding='utf-8',
                            capture_output=True, timeout=30, cwd=b.ROOT)
    if result.returncode or not result.stdout.startswith('DR1-'):
        raise b.Invalid('Delivery reference could not be produced: ' + result.stderr.strip()[-300:])
    return result.stdout.strip()
