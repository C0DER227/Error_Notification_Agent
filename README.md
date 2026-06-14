Error Notification Agent
========================

Lightweight AWS Lambda agent that ingests error messages, filters for important errors, deduplicates repeated occurrences, summarizes the most important message (optionally via an LLM), and sends a single notification email to an Outlook365 client using Microsoft Graph API. Optionally posts to Teams via an incoming webhook.

Features
- Filter rules for important errors: date/time out of range, invalid JSON output, serviceUnavailableException, value too long for type character varying(20)
- Ignore non-actionable messages such as billing pro($'number') messages
- Deduplication + thresholding (configurable)
- Send mail via Microsoft Graph using client credentials
- Optional AI summarizer (OpenAI/Azure) to craft the outgoing message

Environment variables
- `GRAPH_TENANT_ID` - Azure AD tenant id
- `GRAPH_CLIENT_ID` - Azure AD app client id
- `GRAPH_CLIENT_SECRET` - Azure AD app client secret
- `GRAPH_SENDER` - mail `user@domain.com` or `/users/{id | userPrincipalName}` to send on behalf
- `CLIENT_RECIPIENT` - the client email to notify
- `DDB_TABLE` - DynamoDB table name for dedupe counters
- `THRESHOLD_COUNT` - number of repeated occurrences required (default 5)
- `DEDUPE_WINDOW_MIN` - dedupe window in minutes (default 60)
- `OPENAI_API_KEY` - optional OpenAI API key if using AI summarizer
- `TEAMS_WEBHOOK_URL` - optional Teams incoming webhook URL for posting

Quick run (local invocation)
-----------------------------
Install deps:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Invoke handler locally:

```powershell
python -c "from lambda_function import handler; print(handler({'messages':[{'subject':'Example','body':'date/time value out of range at 2026-06-14 12:01','receivedDateTime':'2026-06-14T12:01:00Z','from':'tgomeci@example.com'}]},{}))"
```

Deploy
------
- Create a DynamoDB table named per `DDB_TABLE` with primary key `error_key` (string).
- Deploy the lambda with AWS SAM/console and set environment variables.

Prompt template
---------------
Use the following prompt if enabling the AI summarizer (replace placeholders):

```
You are an assistant that receives a short list of error messages. Choose the single most important message to forward to the client. Prioritize messages matching these patterns: "date/time value out of range", "invalid json output", "serviceUnavailableException", "value too long for type character varying(20)". If multiple messages match, prefer the most recent and include a concise, actionable summary (1-2 sentences) and suggested next step.

Messages:
{messages}

Return a JSON object with keys: "subject", "summary", "details".
```

License: MIT
