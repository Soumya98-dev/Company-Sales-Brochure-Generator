from app.services.scraper import fetch_website_contents
from app.services.link_selector import select_relevant_links
from app.prompts import get_link_system_prompt
import httpx
import asyncio


async def fetch_page_and_all_relevant_links(
    url: str,
    llm_client,
    model,
    *,
    max_pages: int = 8,
    max_concurrency: int = 5,
    retrieval_timeout: float = 30.0,
) -> str:
    """
    This function fetch all the webpage content and formats the retrieved content
    the args are the url as a string, the llm_client, and the model name
    Returns the retrived content from the webpage in a formatted way
    """
    if max_pages <= 0:
        raise ValueError("max_pages must be positive")

    if max_concurrency <= 0:
        raise ValueError("max_concurrency must be positive")

    if retrieval_timeout <= 0:
        raise ValueError("retrieval_timeout must be positive")

    async with (
            asyncio.timeout(retrieval_timeout),
            httpx.AsyncClient(follow_redirects=True) as http_client
        ) :
        contents = await fetch_website_contents(url, http_client)

        relevant_links = await select_relevant_links(
            url, llm_client, get_link_system_prompt(), model, http_client
        )
        result = f"## Landing Page:\n\n{contents}\n ## Relevant Links: \n"

        # Filtering the relevant links
        selected_links = [
            link for link in relevant_links["links"] if link["url"].rstrip("/") != url.rstrip("/")
        ]

        selected_links = selected_links[:max_pages]

        semaphore = asyncio.Semaphore(max_concurrency)

        # Every website must acquire semaphore permit before executing
        async def fetch_with_limits(url: str) -> str:
            async with semaphore:
                return await fetch_website_contents(url, http_client)

        # Creating the coroutine objects
        tasks = [fetch_with_limits(link["url"]) for link in selected_links]

        page_contents = await asyncio.gather(*tasks, return_exceptions=True)

        for content in page_contents:
            if isinstance(content, BaseException):
                raise content

        for link, page_content in zip(selected_links, page_contents, strict=True):
            result += f"\n\n### Link Type: {link["type"]}\n"
            result += f"\n### Link URL: {link["url"]}\n"
            result += f"\n### Page Content: \n{page_content}\n"

        return result
