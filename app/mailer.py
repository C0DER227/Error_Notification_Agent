import os
import requests
import json
from msal import ConfidentialClientApplication

GRAPH_TOKEN_URL = 'https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token'
GRAPH_API = 'https://graph.microsoft.com/v1.0'


class GraphMailer:
    def __init__(self, test_mode: bool = None):
        # test_mode can be passed or read from env var GRAPH_TEST_MODE
        if test_mode is None:
            test_mode = os.environ.get('GRAPH_TEST_MODE', 'false').lower() in ('1', 'true', 'yes')
        self.test_mode = bool(test_mode)
        self.tenant = os.environ.get('GRAPH_TENANT_ID')
        self.client_id = os.environ.get('GRAPH_CLIENT_ID')
        self.client_secret = os.environ.get('GRAPH_CLIENT_SECRET')
        self.sender = os.environ.get('GRAPH_SENDER')
        if not self.test_mode:
            if not all([self.tenant, self.client_id, self.client_secret, self.sender]):
                raise ValueError('GRAPH_TENANT_ID, GRAPH_CLIENT_ID, GRAPH_CLIENT_SECRET and GRAPH_SENDER must be set')
            self.app = ConfidentialClientApplication(self.client_id, authority=f'https://login.microsoftonline.com/{self.tenant}', client_credential=self.client_secret)

    def _get_token(self):
        if self.test_mode:
            return 'MOCK_TOKEN'
        scopes = ['https://graph.microsoft.com/.default']
        resp = self.app.acquire_token_for_client(scopes)
        if 'access_token' not in resp:
            raise RuntimeError('Failed to obtain Graph token: ' + json.dumps(resp))
        return resp['access_token']

    def send_mail(self, recipient, subject, body_text):
        if self.test_mode:
            # simulate sending
            print(f"[MOCK send_mail] to={recipient} subject={subject}")
            return {'status_code': 202, 'mock': True}
        token = self._get_token()
        url = f"{GRAPH_API}/users/{self.sender}/sendMail"
        message = {
            'message': {
                'subject': subject,
                'body': {
                    'contentType': 'Text',
                    'content': body_text,
                },
                'toRecipients': [{'emailAddress': {'address': recipient}}]
            }
        }
        headers = {'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'}
        r = requests.post(url, headers=headers, json=message)
        r.raise_for_status()
        return {'status_code': r.status_code}

    def post_teams(self, webhook_url, title, text):
        if self.test_mode:
            print(f"[MOCK post_teams] webhook={webhook_url} title={title}")
            return {'status_code': 200, 'mock': True}
        payload = {
            'title': title,
            'text': text,
        }
        r = requests.post(webhook_url, json=payload)
        r.raise_for_status()
        return {'status_code': r.status_code}
