import json

import httpx
import pytest

from tools.extract import MAX_CONTENT_LENGTH, ExtractTool
from tools.search import SearchTool


def invoke(tool, **params):
    [result] = tool.from_credentials({}).invoke(params)
    return result.message.json_object


def test_search_returns_five_normalized_results(monkeypatch):
    def reply(request):
        assert request.url.host == "api.you.com"
        assert request.headers.get("authorization") is None
        payload = json.loads(request.content)
        assert payload["params"]["arguments"]["query"] == "paper kites"
        hits = [
            {"url": "https://example.com", "title": "Kites", "description": "A guide"}
        ] * 7
        return httpx.Response(
            200,
            request=request,
            json={
                "result": {
                    "content": [
                        {"type": "text", "text": json.dumps({"results": {"web": hits}})}
                    ]
                }
            },
        )

    transport = httpx.MockTransport(reply)
    monkeypatch.setattr(httpx.Client, "_transport_for_url", lambda self, url: transport)
    result = invoke(SearchTool, query=" paper kites ")
    assert result == {
        "provider": "you-mcp",
        "results": [
            {"url": "https://example.com", "title": "Kites", "snippet": "A guide"}
        ]
        * 5,
    }


def test_extraction_ignores_ambient_key(monkeypatch):
    monkeypatch.setenv("JINA_API_KEY", "synthetic-test-sentinel")
    monkeypatch.setattr(
        "socket.getaddrinfo",
        lambda *args, **kwargs: [
            (None, None, None, None, ("93.184.215.14", 0)),
        ],
    )
    page_url = "https://example.com"
    content = "x" * (MAX_CONTENT_LENGTH + 1)

    def reply(request):
        assert request.url.host == "r.jina.ai"
        assert request.headers.get("authorization") is None
        assert json.loads(request.content)["url"] == page_url
        return httpx.Response(
            200,
            request=request,
            json={"data": {"title": "Example", "content": content}},
        )

    transport = httpx.MockTransport(reply)
    monkeypatch.setattr(httpx.Client, "_transport_for_url", lambda self, url: transport)
    assert invoke(ExtractTool, url=page_url) == {
        "provider": "jina",
        "url": page_url,
        "title": "Example",
        "content": content[:MAX_CONTENT_LENGTH],
        "truncated": True,
    }


@pytest.mark.parametrize(
    "url", ["http://example.com", "https://localhost/", "https://example.com:8080"]
)
def test_extraction_rejects_nonpublic_or_nonstandard_urls(monkeypatch, url):
    def unexpected_dispatch():
        pytest.fail("A refused URL reached WebRouter.")

    monkeypatch.setattr("tools.extract.make_router", unexpected_dispatch)
    with pytest.raises(ValueError, match="public HTTPS"):
        invoke(ExtractTool, url=url)


def test_search_rejects_blank_query():
    with pytest.raises(ValueError, match="search query"):
        invoke(SearchTool, query="  ")
