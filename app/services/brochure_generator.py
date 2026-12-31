from app.prompts import get_brochure_user_prompt, get_brochure_system_prompt
from app.services.context_manager import (
    fetch_page_and_all_relevant_links
)
from openai.types.chat import (
    ChatCompletionSystemMessageParam,
    ChatCompletionUserMessageParam
)  


async def generate_brochur(company_name, url, client, model):
    website_content = await fetch_page_and_all_relevant_links(url, client, model)
    
    user_prompt = get_brochure_user_prompt(company_name, website_content.context)
    
    # LLM API call
    system_prompt_prefix: ChatCompletionSystemMessageParam = {
        "role": "system", "content": get_brochure_system_prompt()
    }
    user_prompt_prefix: ChatCompletionUserMessageParam = {
        "role": "user", "content": user_prompt
    }
        
    response = client.chat.completions.create(
        model = model,
        messages= [system_prompt_prefix, user_prompt_prefix]
    )
        
    result = response.choices[0].message.content
    return result
    
# Stream Brochures
async def stream_brochure(company_name, url, client, model):
    
    system_prompt_prefix: ChatCompletionSystemMessageParam = {
        "role": "system",
        "content": get_brochure_system_prompt()
    }
    
    links = await fetch_page_and_all_relevant_links(url, client, model)
    
    user_prompt_prefix: ChatCompletionUserMessageParam = {
        "role": "user",
        "content": get_brochure_user_prompt(company_name, links.context)
    }
    
    
    stream = client.chat.completions.create(
        model= model,
        messages=[system_prompt_prefix, user_prompt_prefix],
        stream=True
    )
    
    for chunk in stream:
        text = chunk.choices[0].delta.content
        if text:
            yield text
