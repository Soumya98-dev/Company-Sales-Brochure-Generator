from unittest.mock import Mock
import json
from app.services.brochure_generator import generate_brochur
import asyncio
import httpx
from app.services import context_manager


def test_brochur_uses_selected_page_text(monkeypatch):
    homepage = "https://example.com/"
    about_url = "https://example.com/about"

    pages = {homepage: b'<a href="/about">About</a>', about_url: b"<p>We build solar panels.</p>"}

    def handle_request(request):
        url = str(request.url)
        return httpx.Response(200, content=pages[url])

    transport = httpx.MockTransport(handle_request)
    original_client = httpx.AsyncClient

    def make_test_client(**kwargs):
        return original_client(transport=transport, **kwargs)

    monkeypatch.setattr(context_manager.httpx, "AsyncClient", make_test_client)

    def model_response(content):
        response = Mock()
        response.choices = [Mock()]
        response.choices[0].message.content = content
        return response

    client = Mock()
    create = client.chat.completions.create
    create.side_effect = [
        model_response(json.dumps({"links": [{"type": "about", "url": about_url}]})),
        model_response("# Solar Co"),
    ]

    brochure = asyncio.run(generate_brochur("Solar Co", homepage, client, "fixture-model"))

    assert brochure == "# Solar Co"

    messages = create.call_args_list[1].kwargs["messages"]
    assert "We build solar panels." in messages[1]["content"]
