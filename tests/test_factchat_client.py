import json

from app.factchat import FactChatClient


class FakeResponse:
    def read(self):
        return json.dumps(
            {"choices": [{"message": {"content": '{"items": []}'}}]}
        ).encode()

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False


class FakeOpener:
    def __init__(self):
        self.request = None

    def __call__(self, request, timeout):
        self.request = request
        return FakeResponse()


def test_factchat_client_posts_to_gateway_without_network():
    opener = FakeOpener()
    client = FactChatClient(
        base_url="https://factchat-cloud.mindlogic.ai/v1/gateway",
        model="test-model",
        opener=opener,
    )

    response = client.post({"question": "환불", "chunks": []}, api_key="test-key")

    assert response == '{"items": []}'
    assert opener.request.full_url == (
        "https://factchat-cloud.mindlogic.ai/v1/gateway/chat/completions"
    )
    assert opener.request.get_header("Authorization") == "Bearer test-key"
