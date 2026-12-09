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
