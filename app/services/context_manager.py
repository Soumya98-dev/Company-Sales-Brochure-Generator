from app.services.scraper import fetch_website_contents
from app.services.link_selector import select_relevant_links
from app.prompts import get_link_system_prompt
import httpx

async def fetch_page_and_all_relevant_links(url: str, llm_client, model) -> str:
    async with httpx.AsyncClient(follow_redirects=True) as http_client:
        contents =  await fetch_website_contents(url, http_client)   
    
        relevant_links = await select_relevant_links(url, llm_client, get_link_system_prompt(), model, http_client)
        result = f"## Landing Page:\n\n{contents}\n ## Relevant Links: \n"
        
        for link in relevant_links["links"]:
            if link["url"].rstrip("/") == url.rstrip("/"):
                continue
            result += f"\n\n### Link Type: {link["type"]}\n"
            result += f"\n### Link URL: {link["url"]}\n"
            page_content = await fetch_website_contents(link["url"], http_client)
            result += f"\n### Page Content: \n{page_content}\n"
      
    return result

