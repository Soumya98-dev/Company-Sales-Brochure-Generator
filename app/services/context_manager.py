from app.services.scraper import fetch_website_contents
from app.services.link_selector import select_relevant_links
from app.prompts import get_link_system_prompt
import httpx
import asyncio
from dataclasses import dataclass

@dataclass
class FetchedPage:
    source_url: str
    text: str | None = None
    status_code: int | None = None
    error: str | None = None
@dataclass
class RetrievalResult:
    context: str
    failed_pages: list[FetchedPage]
async def fetch_page_and_all_relevant_links(
    url: str,
    llm_client,
    model,
    *,
    max_pages: int = 8,
    max_concurrency: int = 5,
    retrieval_timeout: float = 30.0,
) -> RetrievalResult:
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
        
        contents, homepage_status = await fetch_website_contents(url, http_client)

        selected_links = []
        seen = set()
        
        relevant_links = await select_relevant_links(
            url, llm_client, get_link_system_prompt(), model, http_client
        )
        
        result = f"## Landing Page:\n\n{contents}\n ## Relevant Links: \n"
        
        # Putting the homepage url with the trailing slashes removed in the seen set
        seen.add(url.rstrip("/"))
        
        for link in relevant_links["links"]:
            normalized_url = link["url"].rstrip("/")
            if normalized_url in seen:
                continue

            seen.add(normalized_url)
            selected_links.append(link)
            if len(selected_links) == max_pages:
                break

        semaphore = asyncio.Semaphore(max_concurrency)

        # Every website must acquire semaphore permit before executing
        async def fetch_with_limits(url: str) -> FetchedPage:
            async with semaphore:
                try:
                    text, status_code =  await fetch_website_contents(url, http_client)
                    return FetchedPage(source_url=url, text=text, status_code=status_code)
                
                # Network operation took too long
                except httpx.TimeoutException:
                    return FetchedPage(source_url=url, error="Page request timed out")
                
                # Server sent a response but rejected its status code
                except httpx.HTTPStatusError as exc:
                    return FetchedPage(source_url=url, error=f"HTTP {exc.response.status_code}", status_code=exc.response.status_code)
                
        # Creating the coroutine objects
        tasks = [fetch_with_limits(link["url"]) for link in selected_links]

        page_contents = await asyncio.gather(*tasks, return_exceptions=True)
        
        failed_pages: list[FetchedPage] = []     
        for link, page_content in zip(selected_links, page_contents, strict=True):
            
            # Guard Clause
            if isinstance(page_content, BaseException):
                raise page_content
            
            if page_content.error:
                failed_pages.append(page_content)
                continue  
                   
            result += f"\n\n### Link Type: {link["type"]}\n"
            result += f"\n### Link URL: {link["url"]}\n"
            result += f"\n### Page Content: \n{page_content.text}\n"

        return RetrievalResult(
            context=result,
            failed_pages=failed_pages
        )
