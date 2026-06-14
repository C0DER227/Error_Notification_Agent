import os
import json
try:
    import openai
except Exception:
    openai = None


PROMPT_TEMPLATE = """
You are an assistant that receives a short list of error messages. Choose the single most important message to forward to the client. Prioritize messages matching these patterns: "date/time value out of range", "invalid json output", "serviceUnavailableException", "value too long for type character varying(20)". If multiple messages match, prefer the most recent and include a concise, actionable summary (1-2 sentences) and suggested next step.

Messages:
{messages}

Return a JSON object with keys: subject, summary, details.
"""


def summarize(messages):
    # messages: list of dicts with subject, body, type, received
    api_key = os.environ.get('OPENAI_API_KEY')
    if api_key and openai:
        openai.api_key = api_key
        prompt = PROMPT_TEMPLATE.format(messages=json.dumps(messages, default=str))
        try:
            resp = openai.ChatCompletion.create(
                model=os.environ.get('OPENAI_MODEL', 'gpt-4o-mini'),
                messages=[{"role": "user", "content": prompt}],
                max_tokens=512,
                temperature=0.1,
            )
            text = resp['choices'][0]['message']['content']
            # expect JSON
            try:
                return json.loads(text)
            except Exception:
                return {'subject': messages[0]['subject'], 'summary': text, 'details': text}
        except Exception:
            pass

    # fallback heuristic summarizer
    m = messages[0]
    subj = m.get('subject') or f"Important error: {m.get('type')}"
    summary = f"Detected {m.get('type')}. Most recent occurrence at {m.get('received')}"
    details = m.get('body')
    return {'subject': subj, 'summary': summary, 'details': details}
