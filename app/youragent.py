import json
import os


class YourAgent:
    def __init__(self, llm_client):
        self.llm_client = llm_client

    def answer(self, question, chunks):
        response = self.llm_client.post(
            {"question": question, "chunks": chunks}
        )
        chunk_id = response.get("chunk_id")
        sent_chunk_ids = {chunk["chunk_id"] for chunk in chunks}

        if not chunk_id or chunk_id not in sent_chunk_ids:
            return {"answer": None, "reason": "no_evidence"}

        return {"answer": response.get("answer"), "reason": None}

    def search_and_summarize(self, question, chunks):
        relevant_chunks = self._search(question, chunks)
        if not relevant_chunks:
            return {"items": [], "discarded_count": 0}

        api_key = os.getenv("FACTCHAT_API_KEY")
        if not api_key:
            return self._fallback(relevant_chunks)

        try:
            response = self._request_summary(question, relevant_chunks, api_key)
        except Exception:
            return self._fallback(relevant_chunks)

        items = response.get("items") if isinstance(response, dict) else None
        if not isinstance(items, list):
            return self._fallback(relevant_chunks)

        sent_ids = {chunk["chunk_id"] for chunk in relevant_chunks}
        valid_items = []
        discarded_count = 0
        for item in items:
            if (
                isinstance(item, dict)
                and isinstance(item.get("summary"), str)
                and item["summary"].strip()
                and item.get("chunk_id") in sent_ids
            ):
                valid_items.append(
                    {"summary": item["summary"], "chunk_id": item["chunk_id"]}
                )
            else:
                discarded_count += 1

        return {"items": valid_items, "discarded_count": discarded_count}

    def _search(self, question, chunks):
        terms = set(question.lower().split())
        if not terms:
            return []
        return [
            chunk
            for chunk in chunks
            if any(term in chunk.get("text", "").lower() for term in terms)
        ]

    def _request_summary(self, question, chunks, api_key):
        payload = {"question": question, "chunks": chunks}
        try:
            response = self.llm_client.post(payload, api_key=api_key)
            return self._parse_json(response)
        except json.JSONDecodeError:
            response = self.llm_client.post(payload, api_key=api_key)
            return self._parse_json(response)

    @staticmethod
    def _parse_json(response):
        if isinstance(response, str):
            return json.loads(response)
        if isinstance(response, dict):
            return response
        raise json.JSONDecodeError("response is not JSON", str(response), 0)

    @staticmethod
    def _fallback(chunks):
        return {
            "items": [
                {"summary": chunk["text"], "chunk_id": chunk["chunk_id"]}
                for chunk in chunks
            ],
            "discarded_count": 0,
        }
