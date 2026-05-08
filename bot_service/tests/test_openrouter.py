import httpx
import respx

from app.services.openrouter_client import call_openrouter


@respx.mock
def test_openrouter_call():
    route = respx.post(
        "https://openrouter.ai/api/v1/chat/completions"
    ).mock(
        return_value=httpx.Response(
            200,
            json={
                "choices": [
                    {"message": {"content": "Hello LLM"}}
                ]
            },
        )
    )

    result = call_openrouter("hi")

    assert result == "Hello LLM"
    assert route.called

    request = route.calls[0].request
    body = request.content.decode()

    assert "hi" in body