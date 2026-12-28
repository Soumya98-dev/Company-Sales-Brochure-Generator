def get_links_user_prompt(url: str, links: set[str]) -> str:
    sorted_links = sorted(links)

    user_prompt = f"""
    Here is the list of links of the website {url}
    Please decide which of these are relevant web links for a brochure about the company,
    respond with full https url in json format.
    Do not include Terms Of Service, email, Privacy links
    
    Links:
    
    """

    user_prompt += "\n".join(sorted_links)

    return user_prompt

def get_link_system_prompt():
    link_system_prompt = """
You are provided with a list of links found on a webpage.
You should be able to understand which links should be most relevant to include in a company's sales brochure page,
such as links to the company's about pages, careers page, or the company's page
You should respond in json as in this example:

"links": [
    {"type": "about page", "url": "https://full.url/goes/here/about"}
    {"type": "careers page", "url": "https://another.full.url/careers"}
]

Select a maximum of 5 relevant URLs.

Prioritize company information, product features,
services, pricing and customer information.

Exclude books, login pages, privacy policies
and unrelated external websites.

Only select URLs from the provided list.

"""
    
    return link_system_prompt

def get_brochure_user_prompt(company_name: str, website_content:str) -> str:
    user_prompt = f"""
    You are looking at the company called {company_name}
    Here are the contents of its landing page and other relevant pages
    use this information to make a short brochure of the company in markdown without code blocks.\n\n
    """
    
    user_prompt += website_content
    user_prompt = user_prompt[:5_000]
    
    return user_prompt

def get_brochure_system_prompt():

    brochure_system_prompt = """
    You are an assistant that analyzes several pages of a company website,
    and creates a short brochure about the company for investors, recruits and for prospective customers.
    Respond in markdown without code blocks.
    Include details of company culture, customers and careers/jobs if you have the information.
    """
    
    return brochure_system_prompt