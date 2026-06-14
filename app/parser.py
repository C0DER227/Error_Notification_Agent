import re
from datetime import datetime

PATTERNS = [
    (re.compile(r'date\s*/?time value out of range', re.I), 'date_time_out_of_range'),
    (re.compile(r'invalid\s+json', re.I), 'invalid_json_output'),
    (re.compile(r'serviceUnavailableException', re.I), 'service_unavailable'),
    (re.compile(r'value too long for type character varying\(20\)', re.I), 'value_too_long_varchar_20'),
]

IGNORE_PATTERNS = [
    re.compile(r"pro\(\$'\d+\)'? is billed", re.I),
]


def classify_message(text: str):
    text = text or ''
    for p, name in PATTERNS:
        m = p.search(text)
        if m:
            snippet = text[m.start():m.end()]
            return {'type': name, 'snippet': snippet}
    return None


def is_ignored(text: str):
    for p in IGNORE_PATTERNS:
        if p.search(text or ''):
            return True
    return False


def choose_top(actionable_list):
    # prefer by known priority ordering and most recent
    order = ['date_time_out_of_range', 'invalid_json_output', 'service_unavailable', 'value_too_long_varchar_20']
    best = None
    for t in order:
        filtered = [m for m in actionable_list if m['type'] == t]
        if filtered:
            # choose most recent
            filtered.sort(key=lambda m: m.get('received') or '', reverse=True)
            return filtered[0]

    # fallback: most recent overall
    actionable_list.sort(key=lambda m: m.get('received') or '', reverse=True)
    return actionable_list[0]
