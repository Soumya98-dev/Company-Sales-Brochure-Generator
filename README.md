# Company Sales Brochure Generator

An LLM-powered application that generates company brochures
from publicly available website content for prospective
customers, investors, and recruitment audiences.

The application combines web scraping, LLM-based link
selection, context augmentation, and content generation
using the OpenAI API.

## Features

- Website content extraction using BeautifulSoup
- Absolute URL resolution and duplicate link removal
- LLM-based relevant webpage selection
- JSON response parsing and processing
- Multi-stage LLM orchestration
- Context size management through content truncation
- Markdown-formatted brochure generation

## Architecture

```mermaid
flowchart TD
    A[Company Name and Website URL] --> B[Extract Website Links]
    B --> C[LLM-Based Link Selection]
    C --> D[Parse JSON Response]
    D --> E[Retrieve Relevant Webpage Content]
    E --> F[Prepare LLM Context]
    F --> G[LLM Brochure Generation]
    G --> H[Formatted Markdown Output]
```

## Tech Stack

- Python
- OpenAI API
- BeautifulSoup4
- Requests
- Jupyter Notebook
- Python JSON and urllib libraries

## Project Structure

```text
Company-Sales-Brochure-Generator/
├── main.ipynb       # LLM orchestration and brochure generation
├── scraper.py       # Website content and link extraction
├── .gitignore
└── README.md
```

## Key Engineering Considerations

- Filtering irrelevant and duplicate URLs
- Handling relative and absolute links
- Managing LLM context size
- Handling webpage character encoding
- Grounding generated content in retrieved information
- Separating data retrieval from content generation

## Current Limitations

- Synchronous webpage retrieval
- Limited handling of JavaScript-rendered websites
- Character-based context truncation
- No formal LLM evaluation framework yet

## Future Improvements

- Streaming LLM responses
- Concurrent webpage retrieval
- Structured output validation using Pydantic
- Token-based context management
- Automated testing and LLM evaluation
- FastAPI integration

## Project Status

- Functional proof of concept — core brochure generation
- pipeline implemented and tested on publicly available websites.