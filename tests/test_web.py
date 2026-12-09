import asyncio

from app.web import create_app


class FakeAgent:
    def search_and_summarize(self, question, chunks):
        return {
            "items": [{"summary": "요약", "chunk_id": chunks[0]["chunk_id"]}],
            "discarded_count": 0,
            "stats": {"llm_calls": 1, "llm_failures": 0, "discarded_count": 0},
        }


def _endpoint():
    app = create_app(FakeAgent())
    return next(route.endpoint for route in app.routes if route.path == "/answer")


def test_web_answer_returns_summary_sources_and_stats():
    result = asyncio.run(
        _endpoint()(
            {
                "question": "환불",
                "chunks": [{"chunk_id": "chunk-1", "text": "환불은 7일 이내"}],
            }
        )
    )

    assert result["items"][0]["chunk_id"] == "chunk-1"
    assert result["stats"]["llm_calls"] == 1


def test_web_answer_declares_json_body():
    app = create_app(FakeAgent())
    route = next(route for route in app.routes if route.path == "/answer")

    assert route.body_field is not None


def test_web_answer_rejects_missing_question():
    endpoint = _endpoint()

    result = asyncio.run(endpoint({"chunks": []}))

    assert result.status_code == 400


def test_health_endpoint_returns_ok():
    app = create_app(FakeAgent())
    endpoint = next(route.endpoint for route in app.routes if route.path == "/health")

    assert asyncio.run(endpoint()) == {"status": "ok"}


def test_root_page_is_korean_user_interface():
    app = create_app(FakeAgent())
    endpoint = next(route.endpoint for route in app.routes if route.path == "/")

    result = asyncio.run(endpoint())

    assert result.status_code == 200
    assert "자료 검색 및 요약" in result.body.decode("utf-8")
    assert "질문" in result.body.decode("utf-8")
