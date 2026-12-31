import asyncio
from unittest.mock import AsyncMock

import httpx

from app.services import context_manager


def test_bounded_retrieval_preserves_selection_order(monkeypatch):
    homepage = "https://example.com/"
    links = [
        {"type": "home", "url": homepage},
        {"type": "about", "url": homepage + "about"},
        {"type": "duplicate", "url": homepage + "about/"},
        {"type": "pricing", "url": homepage + "pricing"},
        {"type": "careers", "url": homepage + "careers"},
        {"type": "contact", "url": homepage + "contact"},
    ]

    monkeypatch.setattr(
        context_manager,
        "select_relevant_links",
        AsyncMock(return_value={"links": links}),
    )

    pricing_finished = asyncio.Event()
    started = []
    finished = []
    active = 0
    peak = 0

    async def fake_fetch(url, client):
        nonlocal active, peak

        if url == homepage:
            return "Home", 200

        started.append(url)
        active += 1
        peak = max(peak, active)

        try:
            if url == homepage + "about":
                await pricing_finished.wait()

            finished.append(url)

            if url == homepage + "pricing":
                pricing_finished.set()

            return f"Content for {url}", 200

        finally:
            active -= 1

    monkeypatch.setattr(context_manager, "fetch_website_contents", fake_fetch)

    result = asyncio.run(
        context_manager.fetch_page_and_all_relevant_links(
            homepage,
            llm_client=None,
            model="fixture-model",
            max_pages=3,
            max_concurrency=2,
            retrieval_timeout=2.0,
        )
    )

    expected = [homepage + name for name in ("about", "pricing", "careers")]
    assert started == expected
    assert peak == 2
    assert finished.index(homepage + "pricing") < finished.index(homepage + "about")
    assert result.failed_pages == []
    assert [
        line.removeprefix("### Link URL: ")
        for line in result.context.splitlines()
        if line.startswith("### Link URL: ")
    ] == expected
    assert "### Link Type: about" in result.context


def test_partial_failure_preserves_successful_page(monkeypatch):
    homepage = "https://example.com/"
    links = [
        {"type": name, "url": homepage + name}
        for name in ("pricing", "about", "careers")
    ]
    monkeypatch.setattr(
        context_manager,
        "select_relevant_links",
        AsyncMock(return_value={"links": links}),
    )

    async def fake_fetch(url, client):
        if url == homepage:
            return "Home", 200
        if url == homepage + "about":
            return "We build solar panels.", 200
        request = httpx.Request("GET", url)
        if url == homepage + "pricing":
            raise httpx.ReadTimeout("Timed out", request=request)
        httpx.Response(404, request=request).raise_for_status()

    monkeypatch.setattr(context_manager, "fetch_website_contents", fake_fetch)
    result = asyncio.run(
        context_manager.fetch_page_and_all_relevant_links(
            homepage, llm_client=None, model="fixture-model"
        )
    )

    assert "We build solar panels." in result.context
    assert homepage + "about" in result.context
    assert homepage + "pricing" not in result.context
    assert homepage + "careers" not in result.context
    assert "None" not in result.context
    assert [(page.source_url, page.status_code) for page in result.failed_pages] == [
        (homepage + "pricing", None),
        (homepage + "careers", 404),
    ]
    assert all(page.error and page.text is None for page in result.failed_pages)
