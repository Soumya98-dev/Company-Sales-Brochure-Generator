# Company Sales Brochure Generator

An LLM-powered application that generates company brochures from publicly available website content for prospective customers, investors, and recruitment audiences.

The application combines web scraping, LLM-based link selection, context augmentation, and streaming content generation using the OpenAI API.

## Features

- Website content extraction using BeautifulSoup
- Absolute URL resolution and duplicate link removal
- LLM-based relevant webpage selection
- JSON response parsing and processing
- Multi-stage LLM orchestration
- Character-based context management
- Markdown-formatted brochure generation
- Real-time streaming of LLM-generated content

## Architecture

```mermaid
flowchart TD
    A["Notebook or Python caller"] --> B["Choose full or streamed Markdown"]
    B --> C["context_manager.py opens one HTTPX AsyncClient"]
    C --> D["scraper.py extracts homepage text"]
    D --> E["scraper.py fetches the homepage again to extract links"]
    E --> F["link_selector.py asks OpenAI to select links and parses JSON"]
    F --> G["Skip the homepage and duplicates and keep up to 8 pages"]
    G --> H["Fetch up to 5 pages at once with asyncio"]
    H --> I["Combine homepage and page text in selection order"]
    I --> J["prompts.py limits the user prompt to 5,000 characters"]
    J --> K["brochure_generator.py calls OpenAI"]
    K --> L["generate_brochur returns Markdown"]
    K --> M["stream_brochure yields text chunks"]
    L --> N["Notebook renders Markdown"]
    M --> N
```

## Tech Stack

| Technology | Purpose | Status |
| --- | --- | --- |
| Python | Application logic and orchestration | Implemented |
| OpenAI API | LLM orchestration, content generation and streaming | Implemented |
| BeautifulSoup4 | HTML parsing and content extraction | Implemented |
| Jupyter Notebook | Prototyping and experimentation | Implemented |
| FastAPI | REST API development and streaming endpoints | Planned |
| Pydantic | Schema definition and structured output validation | Planned |
| HTTPX | Asynchronous HTTP requests and connection pooling | Implemented |
| asyncio | Concurrent webpage retrieval | Implemented |
| tiktoken | Token counting and context budget management | Planned |
| Pytest | Offline configuration and pipeline tests | Implemented |
| Docker | Application containerisation | Planned |
| GitHub Actions | CI/CD and automated testing | Planned |

## Project Structure

```text
Company-Sales-Brochure-Generator/
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── prompts.py
│   └── services/
│       ├── __init__.py
│       ├── scraper.py
│       ├── link_selector.py
│       ├── context_manager.py
│       └── brochure_generator.py
├── notebooks/
│   └── main.ipynb
├── tests/
│   ├── test_config.py
│   ├── test_context_manager.py
│   └── test_generator.py
├── docs/
│   ├── BASELINE.md
│   └── Project.MD
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Key Engineering Considerations

- Filtering irrelevant and duplicate URLs
- Handling relative and absolute links
- Managing LLM context size
- Handling webpage character encoding
- Grounding generated content in retrieved website information
- Separating data retrieval from content generation
- Streaming generated content incrementally

## Development Roadmap

- [x] Website content extraction and URL resolution
- [x] LLM-based relevant link selection
- [x] End-to-end brochure generation
- [x] Real-time streaming
- [x] Modular Python application architecture
- [x] Concurrent webpage retrieval using asyncio and HTTPX
- [ ] Structured output validation using Pydantic
- [ ] Token-based context management
- [ ] FastAPI integration with structured and streaming endpoints
- [ ] Automated testing and LLM evaluation
- [ ] Docker containerisation
- [ ] GitHub Actions CI/CD

Detailed implementation milestones, acceptance criteria, and progress tracking are documented in [Project.MD](./docs/Project.MD).

## Local setup and offline tests

From the repository root with Python 3.12 or newer, run:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pytest -q --rootdir=. tests
```

The tests use mocked HTTP and model responses and require no API key. For the notebook, use the virtual environment as the kernel and follow `.env.example` for local settings. The notebook loads `.env` before creating the client. A missing or blank `OPENAI_MODEL` defaults to `gpt-6-luna`. Live calls require `OPENAI_API_KEY` and access to the chosen model.

## Project Status

Each run reuses one HTTPX client. After homepage retrieval and link selection, selected pages load concurrently. The context preserves selection order. Retrieval returns Markdown in `RetrievalResult.context` and records selected-page timeouts and HTTP errors in `failed_pages`.

`fetch_page_and_all_relevant_links` accepts three keyword settings. `max_pages=8` caps selected pages after skipping the homepage and duplicate URLs. `max_concurrency=5` limits simultaneous page fetches. `retrieval_timeout=30.0` sets a deadline in seconds for the whole retrieval block. The scraper uses a 10-second HTTPX timeout for individual network operations. The synchronous model call can delay cancellation until it returns.

The notebook renders Markdown from the Python services. `generate_brochur` returns the full text when awaited and `stream_brochure` yields nonempty text chunks via async iteration. Both accept a company name, URL, client and model. Offline checks used mocked HTTP and model responses.

## Acknowledgement

The initial proof of concept was developed while following the [AI Engineer Core Track: LLM Engineering, RAG, QLoRA, Agents](https://www.udemy.com/course/llm-engineering-master-ai-and-large-language-models/) course. The development roadmap covers planned independent engineering extensions beyond the initial course project.
