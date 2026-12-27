# Brochure PoC baseline

Verified offline on 27 December 2026. [The notebook](../notebooks/main.ipynb) orchestrates the pipeline. [The scraper](../app/services/scraper.py) handles HTTP and HTML parsing.

## Reproduction

Start Jupyter from the repository root and use a kernel that can import `app.services.scraper`. Python 3.13.0 passed syntax checks. Use Python 3.12+ for the notebook's nested f-string quotes.

The empty `requirements.txt` cannot reproduce the environment. In a fresh virtual environment, install the direct dependencies and notebook runner with `python -m pip install requests beautifulsoup4 python-dotenv openai ipython jupyterlab`. Versions are unpinned. This clean setup remains unverified.

For a live demo, the setup cell loads environment configuration with `load_dotenv(override=True)` and creates an OpenAI client. It expects `OPENAI_API_KEY` and uses `gpt-6-luna`. Run the imports, setup, prompts and function definitions in order, skipping preview calls. Choose one entry point with `"BaseCamp", "https://basecamp.com/"`.

- `brochur_generator` displays the finished Markdown.
- `stream_brochure` updates one display as text arrives.

Each entry point makes two model calls. Running every cell once would make seven, including two calls in the link-selection preview alone.

## Data flow

### fetch_website_contents

Takes a URL and returns plain text as a string. BeautifulSoup joins stripped text with spaces. Both scraper functions use synchronous HTTP GET with a 10-second timeout and raise on HTTP errors.

### fetch_website_links

Takes a URL and returns a deduplicated `set[str]` of absolute HTTP(S) links. It resolves relative paths and skips missing, empty and fragment-only references. External sites can enter the set.

### Link selection

`get_links_user_prompt(url)` fetches and sorts links into a prompt. The system prompt asks for up to five URLs from that list, prioritising company, product, pricing and customer information. It excludes unrelated sites, logins and privacy pages.

`select_relevant_links(url)` requests a JSON object, raises on missing content and parses the response with `json.loads`. The downstream code expects this shape.

```json
{"links": [{"type": "about page", "url": "https://example.com/about"}]}
```

### Context and output

`fetch_page_and_all_relevant_links(url)` fetches the homepage twice for text and links. It fetches selected pages sequentially, skipping a homepage match after stripping trailing slashes. It returns a string containing page types, URLs and text.

`get_brochure_user_prompt(company_name, url)` keeps the first 5,000 characters of the combined instructions and source text. A long homepage can push all selected pages out of the prompt.

The system prompt requests short Markdown for investors, recruits and customers together, including culture, customers and careers when supported. Both entry points return `None`. Streaming accumulates each delta and redraws the full response.

## Offline evidence

Two stream updates produced the same final Markdown as the single response. A 6,000-character fixture yielded a 5,000-character prompt.
