"""Local dry-run for the ErrNotificationAgent without Azure or AWS access.

This script runs the lambda handler with mocked Graph and mocked DynamoDB.
Set environment variable GRAPH_TEST_MODE=1 and DDB_TABLE=MOCK (or DDB_MOCK=1).
"""
import os
import sys
import json
from datetime import datetime, timezone
from pathlib import Path

# ensure repo root is on sys.path so imports like `lambda_function` work
repo_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(repo_root))

# enable mocks
os.environ['GRAPH_TEST_MODE'] = 'true'
os.environ['DDB_TABLE'] = 'MOCK'
os.environ['CLIENT_RECIPIENT'] = 'client@example.com'

from lambda_function import handler

if __name__ == '__main__':
    ev = {
        'messages': [
            {'subject': 'Error: date/time value out of range', 'body': 'date/time value out of range 2026-06-14', 'receivedDateTime': datetime.now(timezone.utc).isoformat(), 'from': 'tgomeci@example.com'},
            {'subject': 'Error: invalid json output', 'body': 'invalid json output in response', 'receivedDateTime': datetime.now(timezone.utc).isoformat(), 'from': 'tgomeci@example.com'},
        ]
    }
    print('Running local dry-run with mocks...')
    res = handler(ev)
    print('Result:')
    print(json.dumps(res, indent=2, default=str))
