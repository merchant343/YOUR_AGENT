import json
import urllib.request


class FactChatClient:
    def __init__(self, base_url, model, opener=None, timeout=30):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.opener = opener or urllib.request.urlopen
        self.timeout = timeout

    def post(self, payload, api_key):
        if not self.model:
            raise RuntimeError("FACTCHAT_MODEL is not configured")
        prompt = json.dumps(payload, ensure_ascii=False)
        request_body = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": "Return JSON only. Preserve chunk_id for every evidence-based item.",
                },
                {"role": "user", "content": prompt},
            ],
        }
        request = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(request_body).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with self.opener(request, timeout=self.timeout) as response:
            result = json.loads(response.read().decode("utf-8"))
        return result["choices"][0]["message"]["content"]
