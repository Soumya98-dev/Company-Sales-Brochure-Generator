from app.services.scraper import fetch_website_contents
from app.services.link_selector import select_relevant_links
from app.prompts import get_link_system_prompt

def fetch_page_and_all_relevant_links(url: str, client, model) -> str:
    contents = fetch_website_contents(url)
    
    relevant_links = select_relevant_links(url, client, get_link_system_prompt(), model)
    result = f"## Landing Page:\n\n{contents}\n ## Relevant Links: \n"
    
    for link in relevant_links["links"]:
        if link["url"].rstrip("/") == url.rstrip("/"):
            continue
        result += f"\n\n### Link Type: {link["type"]}\n"
        result += f"\n### Link URL: {link["url"]}\n"
        result += f"\n### Page Content: \n{fetch_website_contents(link["url"])}\n"
      
    return result