from bs4 import BeautifulSoup, Tag
from urllib.parse import urljoin
import httpx

demo_url = "https://basecamp.com/"


async def fetch_website_contents(url: str, client: httpx.AsyncClient) -> tuple[str, int]:
    """Fetch and extract plain text from a webpage"""
    response = await client.get(url, timeout=10)
    response.raise_for_status()

    html_scrap = BeautifulSoup(response.content, "html.parser")
    website_content = html_scrap.get_text(separator=" ", strip=True)

    return website_content, response.status_code


async def fetch_website_links(url: str, client: httpx.AsyncClient) -> set[str]:
    """Extact unique absolute HTTP and HTTPS links from a webpage"""
    links: set[str] = set()

    response = await client.get(url, timeout=10)
    response.raise_for_status()

    scrap = BeautifulSoup(response.content, "html.parser")

    a_tags = scrap.find_all("a")

    for link in a_tags:

        # Guard Clause
        if not isinstance(link, Tag):
            continue

        href = link.get("href")

        if not isinstance(href, str) or not href:
            continue

        if href.startswith("#"):
            continue
        # Converting all url types to absolute
        normalized_url = urljoin(url, href)
        # Absolute URL
        if normalized_url.startswith(("https://", "http://")):
            links.add(normalized_url)

    return links


# if __name__ == "__main__":
#     print(fetch_website_contents(demo_url, client))
#     print(fetch_website_links(demo_url))
