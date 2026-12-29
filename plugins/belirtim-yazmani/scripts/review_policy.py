# SPDX-License-Identifier: GPL-3.0-only
"""Issued review requirements; old evidence keeps its original policy."""
import copy
import bv2 as b

CURRENT_PROTOCOL = '3.4'
LEGACY_PROTOCOL = '3.3'
POLICIES = {
    CURRENT_PROTOCOL: {'roles': {'reader-1': 'COMPLETE_BLIND_REVIEW'},
                       'scenario_readers': ('reader-1',), 'clean_rounds': 1},
    LEGACY_PROTOCOL: {'roles': {'reader-1': 'SCENARIO', 'reader-2': 'SCENARIO',
                              'reader-3': 'FULL_REVIEW'},
                      'scenario_readers': ('reader-1', 'reader-2'), 'clean_rounds': 2},
}


def policy(protocol=CURRENT_PROTOCOL):
    if not isinstance(protocol,str) or protocol not in POLICIES:
        raise b.Invalid('Unsupported review acceptance protocol')
    return copy.deepcopy(POLICIES[protocol])


def round_protocol(record, requests):
    """Infer only from issued identities, never from a self-declared count."""
    if not isinstance(record, dict) or not isinstance(record.get('readers'), list):
        return None
    by_context = {row.get('context_id'): row for row in requests if isinstance(row, dict)
                  and isinstance(row.get('context_id'), str)}
    protocols = set()
    for reader in record['readers']:
        if not isinstance(reader, dict) or not isinstance(reader.get('context_id'), str):
            return None
        request = by_context.get(reader['context_id'], {})
        protocol = request.get('protocol')
        if not isinstance(protocol,str) or protocol not in POLICIES:
            return None
        protocols.add(protocol)
    if len(protocols) != 1:
        return None
    protocol = protocols.pop()
    if record.get('protocol', protocol) != protocol:
        return None
    return protocol


def active_protocol(control):
    rounds = control.get('eval_rounds', [])
    if rounds:
        bound=round_protocol(rounds[-1], control.get('eval_requests', []))
        if bound:return bound
    issued=control.get('eval_requests',[])
    if issued and isinstance(issued[-1],dict) and isinstance(issued[-1].get('protocol'),str) and issued[-1]['protocol'] in POLICIES:
        return issued[-1]['protocol']
    return CURRENT_PROTOCOL


def requirements(control):
    selected = policy(active_protocol(control))
    return {'readers_per_round': len(selected['roles']),
            'clean_rounds': selected['clean_rounds']}


def confirmation_sha(spec, control):
    selected = policy(active_protocol(control))
    return b.digest(b.canonical({'spec_sha256': b.digest(b.canonical(spec)),
        'protocol': active_protocol(control),
        'rounds': control.get('eval_rounds', [])[-selected['clean_rounds']:]}))


def additional_authority(value):
    if value is None:
        return False
    if not isinstance(value, dict) or value.get('confirmed') is not True or any(
            not isinstance(value.get(key), str) or not value[key].strip()
            for key in ('reason', 'receipt')):
        raise b.Invalid('Additional unchanged-snapshot review needs an explicit reason and confirmed receipt')
    return True


def report_clean(report):
    """Public anonymous readiness supports both retained and current deliveries."""
    required = report.get('review_requirements', {'readers_per_round': 3, 'clean_rounds': 2})
    if not isinstance(required, dict) or required not in (
            {'readers_per_round': 1, 'clean_rounds': 1},
            {'readers_per_round': 3, 'clean_rounds': 2}):
        return False
    if any(type(required.get(key)) is not int for key in ('readers_per_round','clean_rounds')):
        return False
    rounds = report.get('rounds')
    count = required['clean_rounds']
    return (isinstance(rounds, list) and len(rounds) >= count
            and all(isinstance(row, dict) and row.get('status') == 'PASS'
                    and row.get('new_open_count') == 0
                    and type(row.get('reader_count')) is int
                    and row['reader_count'] == required['readers_per_round']
                    for row in rounds[-count:]))
