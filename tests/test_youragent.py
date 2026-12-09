from app.youragent import YourAgent


class FakeLLMClient:
    def __init__(self, response):
        self.response = response

    def post(self, *_args, **_kwargs):
        return self.response


def _chunks():
    return [
        {"chunk_id": "chunk-1", "text": "환불은 구매 후 7일 이내에 신청할 수 있습니다."},
    ]


def test_discards_llm_content_without_chunk_id_with_no_evidence():
    llm = FakeLLMClient(
        {
            "answer": "환불은 30일 이내에 가능합니다.",
            "chunk_id": None,
        }
    )
    agent = YourAgent(llm_client=llm)

    result = agent.answer("환불은 언제까지 가능한가요?", _chunks())

    assert result == {"answer": None, "reason": "no_evidence"}


def test_discards_llm_content_with_chunk_id_not_sent_to_llm_with_no_evidence():
    llm = FakeLLMClient(
        {
            "answer": "환불은 30일 이내에 가능합니다.",
            "chunk_id": "chunk-not-sent",
        }
    )
    agent = YourAgent(llm_client=llm)

    result = agent.answer("환불은 언제까지 가능한가요?", _chunks())

    assert result == {"answer": None, "reason": "no_evidence"}
