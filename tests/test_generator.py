import pytest
from unittest.mock import Mock
from app.services import scraper
import json
from app.services.brochure_generator import generate_brochur

def test_brochur_uses_selected_page_text(monkeypatch):
    homepage = "https://example.com/"
    about_url = "https://example.com/about"
    
    pages = {
        homepage: b'<a href="/about">About</a>',
        about_url: b"<p>We build solar panels.</p>"
    }
    
    def fake_get(url, timeout):
        response = Mock()
        response.content = pages[url]
        return response

    monkeypatch.setattr(scraper.requests, "get", fake_get)
    
    assert scraper.fetch_website_links(homepage) == {about_url}
    assert scraper.fetch_website_contents(about_url) == "We build solar panels."
    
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
    
    assert generate_brochur("Solar Co", homepage, client, "fixture-model") == "# Solar Co"
    
    messages = create.call_args_list[1].kwargs["messages"]
    assert "We build solar panels." in messages[1]["content"]
    