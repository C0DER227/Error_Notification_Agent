import os
import json
from datetime import datetime, timezone

from app import parser as parser_mod
from app import dedupe
from app import ai_summarizer
from app import mailer

THRESHOLD = int(os.environ.get('THRESHOLD_COUNT', '5'))


def handler(event, context=None):
    messages = event.get('messages', [])
    if not messages:
        return {'status': 'no_messages'}

    actionable = []
    for msg in messages:
        body = msg.get('body', '')
        subj = msg.get('subject', '')
        received = msg.get('receivedDateTime')
        found = parser_mod.classify_message(subj + "\n" + body)
        if found and not parser_mod.is_ignored(subj + "\n" + body):
            actionable.append({
                'subject': subj,
                'body': body,
                'received': received,
                'type': found['type'],
                'snippet': found['snippet'],
            })

    if not actionable:
        return {'status': 'no_actionable_messages'}

    # choose top candidate (prefers known priority types and most recent)
    top = parser_mod.choose_top(actionable)
    # build dedupe key
    key = f"{top['type']}|{top['snippet'][:200]}"

    table = os.environ.get('DDB_TABLE')
    if not table:
        return {'error': 'DDB_TABLE not configured'}

    dd = dedupe.Dedupe(table_name=table)
    count = dd.increment_count(key)

    if count < THRESHOLD:
        return {'status': 'count_below_threshold', 'count': count}

    # prepare summary (LLM if available)
    summary = ai_summarizer.summarize([top])

    # send mail via Graph
    gm = mailer.GraphMailer()
    recipient = os.environ.get('CLIENT_RECIPIENT')
    if not recipient:
        return {'error': 'CLIENT_RECIPIENT not configured'}

    subject = summary.get('subject') or f"Important error: {top['type']}"
    body = summary.get('details') or summary.get('summary') or top['body']

    sent = gm.send_mail(recipient, subject, body)

    # optional Teams post
    teams_url = os.environ.get('TEAMS_WEBHOOK_URL')
    if teams_url:
        gm.post_teams(teams_url, subject, body)

    return {'status': 'sent', 'count': count, 'result': sent}


if __name__ == '__main__':
    # quick local test
    ev = {
        'messages': [
            {'subject': 'Error: date/time value out of range', 'body': 'date/time value out of range 2026-06-14', 'receivedDateTime': datetime.now(timezone.utc).isoformat(), 'from': 'tgomeci@example.com'}
        ]
    }
    print(handler(ev))
