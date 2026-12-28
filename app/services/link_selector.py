from app.services.scraper import fetch_website_links
from openai.types.chat import (
    ChatCompletionMessageParam,
    ChatCompletionSystemMessageParam,
    ChatCompletionUserMessageParam
)  
from app.prompts import get_links_user_prompt
from openai import OpenAI
import json

def select_relevant_links(url: str, client: OpenAI, link_system_prompt, model: str):
    links = fetch_website_links(url)
    
    system_prompt_prefix: ChatCompletionSystemMessageParam = {
        "role": "system", "content": link_system_prompt
    }
    
    user_prompt_prefix: ChatCompletionUserMessageParam = {
        "role": "user", "content": get_links_user_prompt(url, links)
    }
    
    response = client.chat.completions.create(
        model = model,
        messages = [system_prompt_prefix, user_prompt_prefix],
        response_format = {"type": "json_object"}
    )
    
    result = response.choices[0].message.content
    
    # Guard Clause
    if result is None:
        raise ValueError("LLM returned no content")
    
    links = json.loads(result)
    return links