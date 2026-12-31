# Company Sales Brochure Generator — Engineering Roadmap

Last updated: 2026-12-27  
Repository: https://github.com/Soumya98-dev/Company-Sales-Brochure-Generator  
Course: AI Engineer Core Track: LLM Engineering, RAG, QLoRA, Agents (Udemy)

## 1. Objective

Evolve the existing Week 1 notebook proof of concept into a maintainable, tested Python/FastAPI service that generates source-grounded company brochures for prospective clients, investors and recruitment audiences.

Input: company name, public website URL, target audience.  
Output: validated structured brochure (JSON) or live Markdown stream, source references and warnings when evidence is insufficient.

This is a learning-by-doing project. Keep the initial notebook as a working reference. Do not start from scratch, blindly copy course code, or introduce unnecessary frameworks.

## 2. Current state and next task

Baseline recorded from the repository README, repository file listing and commit history on 2026-12-27, plus the user's confirmation. The notebook cells and actual execution have not yet been independently verified. Codex must inspect them before changing code.

- [x] Website scraping and link extraction using BeautifulSoup and requests (reported).
- [x] Absolute URL resolution and duplicate link removal (reported).
- [x] LLM-based relevant link selection and JSON parsing (reported).
- [x] End-to-end brochure generation and Markdown formatting (reported).
- [x] Notebook streaming functionality (confirmed by user and visible commit).
- [x] Establish a reproducible baseline and record existing behavior (M1.1).

**Current milestone:** M3 — Structured output validation.  
**Next task:** M3.1 — Define the Pydantic link selection models in app/schemas.py.

## 3. Instructions for Codex

At the start of every session:

1. Read this file, applicable AGENTS.md files, README, dependency configuration, existing code, and relevant tests.
2. Check Git status; preserve uncommitted user work. Never overwrite unrelated changes.
3. Reconcile task status against actual files/tests. Do not mark work done based on an intended change, a README claim, or an untested implementation.
4. Select the earliest incomplete, unblocked task whose prerequisites are complete, unless Deep explicitly requests another task.
5. When asked "what next?", **recommend only that task**, explain what it teaches, relevant files, prerequisites, acceptance criteria, and a small implementation plan. Do not modify code for a guidance-only request.
6. Teach first: give an implementable hint or pseudocode and let Deep attempt it. Provide complete code only when explicitly requested. When asked to implement, keep the change scoped to the selected task and explain key decisions.
7. Run applicable checks/tests after edits when possible. Distinguish mocked tests, live integration checks, manual observations, and unrun checks. Do not make paid LLM calls against a live account without approval; use mocks/fixtures by default.
8. Update this file only after verifying actual progress: check completed items, add test evidence to the progress log, identify blockers, and update Current milestone / Next task above. Leave incomplete tasks unchecked; record partially finished work explicitly.
9. Update README to reflect implemented functionality, not future features. Suggest one descriptive Git commit message. Do not commit, push, deploy, or publish without user instruction.

End each implementation session with this summary:

- Task ID and completion status: Done / Partial / Blocked
- What changed and why
- Tests/checks executed, outcomes and remaining gaps
- Concepts learned and one interview-relevant takeaway
- Suggested commit message
- Next task (one only)

## 4. Architecture and scope

```mermaid
flowchart TD
    A[Company URL and audience] --> B[Request validation]
    B --> C[Fetch homepage and discover links]
    C --> D[LLM link selection and schema validation]
    D --> E[Verify selected URLs against allowed URLs]
    E --> F[Bounded async webpage retrieval]
    F --> G[Clean, deduplicate and budget source context]
    G --> H[LLM generation]
    H --> I[Validated structured JSON]
    H --> J[Markdown stream]
    I --> K[Client]
    J --> K
```

Cross-cutting: timeouts, error handling, source provenance, security, request logging, evaluation.

Stack: Python, FastAPI, Pydantic, HTTPX, asyncio, BeautifulSoup, OpenAI SDK, model-appropriate tokeniser (e.g. tiktoken), Pytest, Docker, GitHub Actions. Use the existing dependency tooling if present; do not create competing dependency manifests.

### Planned repository layout

Adapt the structure to real files and conventions after inspection; this is not a claim that these files already exist.

```text
Company-Sales-Brochure-Generator/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── schemas.py
│   ├── prompts.py
│   ├── exceptions.py
│   ├── routers/
│   │   └── brochure.py
│   ├── services/
│   │   ├── scraper.py
│   │   ├── link_selector.py
│   │   ├── context_manager.py
│   │   └── brochure_generator.py
│   └── utils/
│       └── token_counter.py
├── notebooks/
│   └── main.ipynb
├── tests/
│   ├── fixtures/
│   ├── test_scraper.py
│   ├── test_link_selector.py
│   ├── test_context_manager.py
│   ├── test_generator.py
│   └── test_api.py
├── evaluation/
│   ├── dataset.json
│   ├── evaluator.py
│   └── results/
├── .github/workflows/ci.yml
├── .env.example
├── .gitignore
├── requirements.txt (or existing package manifest)
├── Dockerfile
├── README.md
└── Project.MD
```

Non-goals for v1: RAG/vector database, agents, fine-tuning, distributed workers, Redis, database, React UI and Kubernetes. Add infrastructure only for an identified requirement. Support public HTML pages; JavaScript-heavy sites, authenticated sites, PDFs and anti-bot challenges are out of scope.

## 5. Milestones and task checklist

Target schedule: 27 Dec 2026 – 3 Jan 2027. Dates are estimates; advance on acceptance criteria, not the calendar. Build offline tests alongside each milestone; M6 consolidates coverage and evaluation.

### M1 — Modularise the current PoC (27 December)

- [x] **M1.1** Inspect notebook and scraper, document existing functions, prompts, data flow, dependencies and reproduction steps.
- [x] **M1.2** Move reusable scraping logic, link selection, prompts, brochure generation and streaming into small modules; preserve notebook as a demo importing those modules.
- [x] **M1.3** Add environment-based configuration, example environment file (no secrets), reproducible dependencies and an offline end-to-end smoke test with mocked HTTP/LLM.

**Acceptance:** pipeline can be invoked from Python outside Jupyter; original notebook behavior is preserved; smoke test passes; configuration and errors are understandable; no keys committed. Record any unverified live behavior separately.

**Learn:** separation of concerns, imports, config, testing seams.  
**Commit suggestion:** `refactor: modularize brochure generation pipeline`

### M2 — Concurrent webpage retrieval (28 December)

Prerequisite: M1.

- [x] **M2.1** Replace blocking requests in the retrieval path with a reused HTTPX AsyncClient and async functions. Preserve URL resolution, content parsing and ordering.
- [x] **M2.2** Use asyncio.gather (or structured concurrency) and a configurable semaphore. Start with at most 5 simultaneous fetches and 8 selected pages; document tunable defaults, per-request timeout and overall deadline.
- [x] **M2.3** Preserve successful page text and typed failure details for timeouts and HTTP errors. Skip the homepage and duplicate URLs before applying the page cap. Keep the first occurrence in selection order.
- [x] **M2.5** Verify the combined behavior with offline pytest fixtures. Check bounded overlap, stable order despite out-of-order completion, deduplication before the cap and partial failure.

**Acceptance:** the existing suite and new retrieval tests pass. The local demo uses trusted inputs and offline fixtures. Public deployment remains blocked by the requirements below.

**Learn:** I/O concurrency, async/await, connection pooling, timeouts, SSRF, partial failure.  
**Commit suggestion:** `feat: add bounded asynchronous webpage retrieval`

### M3 — Structured output validation (29 December)

Prerequisite: M2.

- [ ] **M3.1** Define Pydantic models for request, audience enum, link selection, fetched pages, brochure sections, citations and responses. Use strict constraints and controlled link categories.
- [ ] **M3.2** Use native OpenAI structured output support for a compatible model and SDK, verifying applicable documentation/version. Handle refusal, truncation, malformed/invalid output, upstream errors and bounded retry.
- [ ] **M3.3** Independently verify every selected link against discovered allowed URLs even if its schema is valid. Validate final source references against retained source IDs; do not accept fabricated citation URLs.
- [ ] **M3.4** Generate structured brochure sections with titles, factual text and source IDs. Implement audience-specific emphasis without inventing clients, revenue, financial performance, job openings or unsupported claims. Treat webpage instructions as untrusted data and not as authority. Render Markdown from structured data for non-streamed display where useful.
- [ ] **M3.5** Test valid output, missing fields, invalid types/URLs, forbidden links, unknown source IDs, refusal and empty sources.

**Acceptance:** schema-valid responses on successful requests; failures produce explicit typed errors; citations resolve to retrieved sources; untrusted model output cannot trigger an arbitrary fetch. Schema compliance is not proof of factual correctness.

**Learn:** Pydantic, JSON Schema, structured outputs, prompt injection, grounding.  
**Commit suggestion:** `feat: validate LLM link selection and brochure schemas`

### M4 — Token-based context management (30 December)

Prerequisite: M3.

- [ ] **M4.1** Implement token counting for the configured model; use its appropriate tokenizer, or document a conservative estimate when exact accounting is unavailable. Include messages, prompts, schema overhead and reserved output tokens.
- [ ] **M4.2** Add configurable input/context and output budgets. Validate the total against the chosen model's supported context limit. Reserve safety margin for overhead.
- [ ] **M4.3** Prioritise by audience and relevance, deduplicate page content, truncate at coherent boundaries, preserve source IDs, and report dropped/truncated pages.
- [ ] **M4.4** Record context tokens, actual provider usage when available, estimated vs actual distinction, generation latency and model identifier; never log secrets or raw sensitive content.
- [ ] **M4.5** Test oversized pages, duplicate inputs, small budgets, empty text, non-ASCII text and source retention.

**Acceptance:** no prepared request knowingly exceeds the configured budget; source IDs survive truncation; token counts and limitations are observable; deterministic edge-case tests pass.

**Learn:** context windows, prompt packing, token spend, cost/quality trade-offs.  
**Commit suggestion:** `feat: implement token-aware source context budgeting`

### M5 — FastAPI integration and streaming (31 December)

Prerequisite: M4. Local API development uses trusted inputs and mocks. Public deployment requires the security checks in Future improvements.

- [ ] **M5.1** Add application factory / FastAPI app, dependency injection and lifecycle-managed HTTP/async LLM clients. Avoid blocking I/O in async handlers; reuse services, not notebook calls.
- [ ] **M5.2** Add GET /health (no paid API call) and POST /api/v1/brochures/generate returning validated structured JSON. Validate input and audience; map invalid input, unavailable upstream and timeouts to appropriate HTTP errors.
- [ ] **M5.3** Add POST /api/v1/brochures/stream using StreamingResponse with SSE events (progress/delta/done/error) or documented streamed text protocol. Preserve responsive streaming; handle client disconnect and cancellation; after headers are committed, signal errors within the stream. Do not promise each chunk is schema-valid.
- [ ] **M5.4** Add request IDs, stage timings, usage reporting, controlled error messages, request/concurrency limits and configuration-driven model selection.
- [ ] **M5.5** Verify Swagger UI at /docs, normal and streaming examples, invalid input, upstream faults and disconnect behavior using mock dependencies. Add README run commands and example curl requests.

**Acceptance:** both generation paths work with deterministic mocks; structured JSON passes its schema; stream has clear terminal outcome; no raw traceback/secrets returned; application starts locally. Never present partially streamed content as a validated brochure. Do not expose publicly without auth/rate limiting and verified outbound protections.

**Learn:** REST API design, dependency injection, async routes, SSE, exception handling, observability.  
**Commit suggestion:** `feat: expose structured and streaming brochure APIs`

### M6 — Automated testing and LLM evaluation (1–2 January)

Prerequisite: M5. Keep unit tests and live evaluation separate.

- [ ] **M6.1** Consolidate automated tests for scraper, URL safety, concurrency, link validation, token budget, generation, API request/response and streaming. Use saved synthetic or authorised public HTML fixtures, mock upstreams and avoid live network in default pytest suite.
- [ ] **M6.2** Build a versioned dataset of 10–15 representative cases with saved source text, expected key facts, expected relevant link categories, audience and unsupported-claim traps. Include missing pages, irrelevant content and adversarial instructions. Avoid including sensitive data or third-party content not appropriate to redistribute.
- [ ] **M6.3** Implement a repeatable evaluation runner recording model ID, prompt version, dataset version, timestamps, metrics, errors and selected example failures. Implement clear metric denominators and scoring rubric.
- [ ] **M6.4** Measure:
  - Schema pass rate = valid outputs / attempted generations.
  - Link precision and recall against labeled relevant links.
  - Claim groundedness = supported factual claims / assessable factual claims; manually review sample claims and record unassessable cases separately.
  - Citation validity = citation IDs that resolve to retained sources / total citation IDs.
  - Audience relevance / completeness against explicit rubric and expected facts.
  - End-to-end latency, retrieval latency and token usage (report median, p95 only with sample size and measurement conditions).
- [ ] **M6.5** Execute offline regression checks; with user approval run a cost-bounded live model evaluation on fixed cases, recording actual results. Where using an LLM judge, store its rubric and version and check a sample manually; don't equate judge scores with ground truth.
- [ ] **M6.6** Compare baseline and improved prompts or models on identical fixtures. Record failed cases, cost/latency/quality trade-offs and follow-up fixes. Do not fabricate test counts, scores or improvement percentages.

**Acceptance:** default pytest runs without a key or external network; evaluation dataset and runner reproduce scoring; measured metrics and failures documented; distinguish fixture-only results from live LLM results. Report pending live evaluation truthfully if not approved/run.

**Learn:** mocking, regression testing, labeled datasets, evaluation design, hallucination detection.  
**Commit suggestions:** `test: cover brochure pipeline and API edge cases`; `feat: add reproducible LLM evaluation runner`

### M7 — Packaging, CI and portfolio release (3 January)

Prerequisite: M6; no need to wait for a live evaluation to configure offline CI.

- [ ] **M7.1** Add Dockerfile using a non-root runtime user and .dockerignore; inject secrets at runtime. Build and run locally; test health and offline smoke checks.
- [ ] **M7.2** Add GitHub Actions CI for dependency install, formatting/lint if configured, and pytest. Keep API keys and paid real-model calls out of default CI.
- [ ] **M7.3** Update README: problem, course origin, independently engineered additions, architecture, stack, setup, API examples, testing/evaluation commands, actual evidence, limitations and security considerations.
- [ ] **M7.4** Capture one real or clearly labeled fixture demo and evaluation/benchmark artifacts; redact credentials. Verify clean setup as documented. Optional deployment is a distinct milestone after local security, authentication, quotas, egress restrictions and cost controls are verified.

**Acceptance:** container starts; offline CI test job passes (or local verification and CI status separately recorded); README claims match demonstrable features; no credentials exposed; limitations documented.

**Learn:** containerisation, CI/CD, reproducibility, engineering documentation.  
**Commit suggestion:** `chore: package service and automate regression testing`

## Future improvements

- Reliability and evaluation — bounded retries with backoff for transient failures, extended malformed URL and non-HTML cases, and a reproducible sequential versus concurrent latency comparison using identical fixtures.
- **M2.4 — Public deployment blocker.** Before exposing the service, enforce HTTP(S), canonical approved same-site URLs and discovered-link validation. Reject embedded credentials, private, loopback, link-local, reserved and metadata addresses including IPv6. Verify DNS, every redirect and the actual connection destination against rebinding, or enforce equivalent restrictive egress controls. Bound redirects and response bytes, respect robots and site terms, and verify these protections with tests. Authentication, rate limits and the other deployment checks below remain mandatory.

## 6. Definition of done for v1

- [ ] All required milestones verified, with evidence recorded.
- [ ] One command to run locally, clear environment setup.
- [ ] One structured generation endpoint and one working streaming endpoint.
- [ ] Concurrent retrieval, enforced URL policy, token budget, schema validation.
- [ ] Automated offline tests and an independently runnable evaluation harness.
- [ ] Actual benchmark/evaluation evidence (label live evaluation status honestly).
- [ ] Docker and CI setup verified; no secrets committed.
- [ ] README explains limitations and the difference between course baseline and original engineering additions.

Do not call this a production-ready service merely because it has an API or Dockerfile. A public multi-user deployment requires additional threat modelling, authentication, rate limiting, monitoring and operational checks.

## 7. Progress log (append, don't erase)

| Date | Task | Status | Evidence / notes | Next task |
|---|---|---|---|---|
| 2026-12-27 | Initial notebook PoC | Reported complete | User confirmation, repository README and streaming commit visible; individual code cells and execution not independently verified | M1.1 |
| 2026-12-27 | M1.1 | Done | [Baseline](BASELINE.md) recorded. Python 3.13.0 via python3 -B with inline assertions passed mocked scraping, both generation paths and truncation. Clean installation and live execution pending. | M1.2 |
| 2026-12-29 | M1.2 | Done | Extracted prompts, selection, context and generation into app modules. Python 3.13 via python3 -B with inline assertions and mocked HTTP, model and display passed both notebook demos, identical source prompts and incremental streaming with empty chunks skipped. Live execution pending. | M1.3 |
| 2026-12-29 | M1.3 | Done | Added runtime model configuration, notebook setup, .env.example, pinned direct dependencies and tests. `.venv/bin/python -m pytest -q --rootdir=. tests` passed all 4 tests, including selected page text in the mocked brochure request. Live execution pending. | M2.1 |
| 2026-12-30 | M2.1 | Done | Migrated retrieval and notebook to HTTPX async calls. `.venv/bin/python -m pytest -q --rootdir=. tests` passed all 4 tests. Offline notebook checks preserved source order and incremental display. Model calls remain synchronous. | M2.2 |
| 2026-12-30 | M2.2 | Done | Context manager and README updated. `.venv/bin/python -m pytest -q --rootdir=. tests` passed 4 tests. Inline async fixtures verified the eight-page cap, peak concurrency of five and two, stable order and timeout cancellation. A delayed homepage timed out before selection. Synchronous model calls can delay cancellation. | M2.3 |
| 2027-01-01 | M2.3 and M2.5 | Done | Updated scraper, context manager, generator and retrieval tests. `.venv/bin/python -m pytest -q --rootdir=. tests` passed all 6 tests. Offline fixtures verified deduplication before the cap, peak concurrency of two, stable output order and partial failure with a timeout and HTTP 404. M2.4 remains a public deployment blocker. | M3.1 |

Log format for additional entries: date, task ID, Done/Partial/Blocked, actual files changed, exact test commands/results or blockers, then next task. Store longer benchmark and eval output under evaluation/results or docs and link relative paths here. Keep notes brief.

## 8. Daily learning plan

Continue the Udemy course separately; as of 27 December, the course page showed 31/210 lectures complete and Week 2 underway. Suggested split of GenAI study time: approximately 65% project engineering and 35% course learning, adjusted around ongoing work and other interview prep.

| Course topic | Project relevance |
|---|---|
| Week 1: LLM fundamentals | Initial completed PoC |
| Week 2: Frontier APIs / tools | Apply API and model interaction concepts |
| Week 3: Open-source models | Learn separately; no forced migration |
| Week 4: Evaluation | Compare prompts/models using M6 harness |
| Week 5: RAG | Apply to DocumentIQ, not mandatory here |
| Weeks 6–8: training, fine-tuning, agents | Continue later; no forced scope expansion |

## 9. Useful Codex prompts

Starting the next session:

> Read Project.MD and the current repository. Check what is actually implemented and identify my next incomplete task. Explain the concept, the files involved and the acceptance criteria. Guide me step by step without writing the full implementation.

After attempting a task:

> Review my changes for the current Project.MD task. Check correctness, edge cases and test coverage. Run appropriate offline checks. Explain what I need to fix before marking the task done.

After verifying a task:

> Update Project.MD with verified status, test evidence, the progress log and the next task. Suggest a commit message; do not commit or push.

## 10. Interview readiness checklist

By v1, be able to explain from your actual implementation:
- [ ] Why asyncio is appropriate for webpage retrieval and where blocking code hurts.
- [ ] How you bound concurrency and handle partial failures.
- [ ] Why structured output validation does not guarantee factual accuracy.
- [ ] How your token budget reserves room for generation and reduces cost risk.
- [ ] How streaming differs from normal API responses and what happens on disconnect.
- [ ] How you defend against unsafe URLs and untrusted webpage instructions.
- [ ] How unit tests differ from live LLM evaluation and what your measured results actually show.
- [ ] How Docker and CI make the application reproducible.
