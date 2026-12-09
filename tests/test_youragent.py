from app.youragent import YourAgent


class FakeLLMClient:
    def __init__(self, response):
        self.response = response

    def post(self, *_args, **_kwargs):
        return self.response


class SequenceLLMClient:
    def __init__(self, responses):
        self.responses = iter(responses)
        self.calls = 0

    def post(self, *_args, **_kwargs):
        self.calls += 1
        return next(self.responses)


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


def test_retries_once_when_llm_response_is_not_json(monkeypatch):
    monkeypatch.setenv("FACTCHAT_API_KEY", "test-key")
    llm = SequenceLLMClient(
        [
            "not json",
            '{"items": [{"summary": "7일 이내 환불", "chunk_id": "chunk-1"}]}',
        ]
    )
    agent = YourAgent(llm_client=llm)

    result = agent.search_and_summarize("환불", _chunks())

    assert llm.calls == 2
    assert result == {
        "items": [{"summary": "7일 이내 환불", "chunk_id": "chunk-1"}],
        "discarded_count": 0,
        "stats": {"llm_calls": 2, "llm_failures": 0, "discarded_count": 0},
    }


def test_discards_invalid_items_and_records_count(monkeypatch):
    monkeypatch.setenv("FACTCHAT_API_KEY", "test-key")
    llm = FakeLLMClient(
        {
            "items": [
                {"summary": "7일 이내 환불", "chunk_id": "chunk-1"},
                {"summary": "근거 없음", "chunk_id": "not-sent"},
                {"summary": "출처 누락"},
            ]
        }
    )
    agent = YourAgent(llm_client=llm)

    result = agent.search_and_summarize("환불", _chunks())

    assert result == {
        "items": [{"summary": "7일 이내 환불", "chunk_id": "chunk-1"}],
        "discarded_count": 2,
        "stats": {"llm_calls": 1, "llm_failures": 0, "discarded_count": 2},
    }


def test_uses_rule_based_fallback_when_api_key_is_missing(monkeypatch):
    monkeypatch.delenv("FACTCHAT_API_KEY", raising=False)
    llm = SequenceLLMClient([])
    agent = YourAgent(llm_client=llm)

    result = agent.search_and_summarize("환불", _chunks())

    assert llm.calls == 0
    assert result == {
        "items": [{"summary": _chunks()[0]["text"], "chunk_id": "chunk-1"}],
        "discarded_count": 0,
        "stats": {"llm_calls": 0, "llm_failures": 0, "discarded_count": 0},
    }


def test_uses_rule_based_fallback_when_llm_call_fails(monkeypatch):
    monkeypatch.setenv("FACTCHAT_API_KEY", "test-key")

    class FailingLLMClient:
        def post(self, *_args, **_kwargs):
            raise RuntimeError("service unavailable")

    agent = YourAgent(llm_client=FailingLLMClient())

    result = agent.search_and_summarize("환불", _chunks())

    assert result == {
        "items": [{"summary": _chunks()[0]["text"], "chunk_id": "chunk-1"}],
        "discarded_count": 0,
        "stats": {"llm_calls": 1, "llm_failures": 1, "discarded_count": 0},
    }


def test_exposes_call_failure_and_discard_counts_in_stats(monkeypatch):
    monkeypatch.setenv("FACTCHAT_API_KEY", "test-key")

    class FailingLLMClient:
        def post(self, *_args, **_kwargs):
            raise RuntimeError("service unavailable")

    result = YourAgent(llm_client=FailingLLMClient()).search_and_summarize(
        "환불", _chunks()
    )

    assert result["stats"] == {
        "llm_calls": 1,
        "llm_failures": 1,
        "discarded_count": 0,
    }
