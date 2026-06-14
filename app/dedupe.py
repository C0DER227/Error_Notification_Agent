import os
import time
import boto3
from botocore.exceptions import ClientError


class Dedupe:
    def __init__(self, table_name=None):
        self.table_name = table_name or os.environ.get('DDB_TABLE')
        # support a mock in-memory mode for local dry-runs when DDB_TABLE == 'MOCK' or DDB_MOCK env var set
        ddb_mock_env = os.environ.get('DDB_MOCK', 'false').lower() in ('1', 'true', 'yes')
        if self.table_name == 'MOCK' or ddb_mock_env:
            self._mock = True
            self._store = {}
            self.table = None
        else:
            self._mock = False
            self.dynamodb = boto3.resource('dynamodb')
            self.table = self.dynamodb.Table(self.table_name)

    def increment_count(self, error_key, window_min=60):
        now = int(time.time())
        if self._mock:
            item = self._store.get(error_key)
            if not item:
                self._store[error_key] = {'count': 1, 'last_seen': now}
                return 1
            last = int(item.get('last_seen', 0))
            count = int(item.get('count', 0))
            if now - last > window_min * 60:
                count = 1
            else:
                count += 1
            self._store[error_key] = {'count': count, 'last_seen': now}
            return count

        try:
            resp = self.table.get_item(Key={'error_key': error_key})
            item = resp.get('Item')
            if not item:
                # create
                self.table.put_item(Item={'error_key': error_key, 'count': 1, 'last_seen': now})
                return 1

            last = int(item.get('last_seen', 0))
            count = int(item.get('count', 0))
            if now - last > window_min * 60:
                count = 1
            else:
                count += 1

            self.table.put_item(Item={'error_key': error_key, 'count': count, 'last_seen': now})
            return count

        except ClientError as e:
            raise
