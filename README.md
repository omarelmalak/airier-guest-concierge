<div align="center">

# airier

**Guest texts → retrieve → rank → route → reply** — an AI SMS concierge for short-term rentals

&nbsp;

<img src="https://github.com/user-attachments/assets/17140c7d-d9ec-4ea8-aa1f-07fd3e1ee1d3" alt="Airier landing page: The host that never sleeps" width="900">

&nbsp;

[![Rails](https://img.shields.io/badge/API-Rails%208-CC0000?style=for-the-badge&logo=rubyonrails&logoColor=white)](backend/)
[![Worker](https://img.shields.io/badge/Worker-Flask%20%2B%20Celery-3776AB?style=for-the-badge&logo=python&logoColor=white)](worker/)
[![Frontend](https://img.shields.io/badge/Dashboard-React%20%2B%20Vite-61DAFB?style=for-the-badge&logo=react&logoColor=black)](frontend/)

[![Gemini](https://img.shields.io/badge/LLM-Gemini-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white)](worker/app/services/llm_client.py)
[![Cohere](https://img.shields.io/badge/Embeddings-Cohere%20multilingual-39594D?style=for-the-badge)](worker/app/services/cohere_embedder.py)
[![Twilio](https://img.shields.io/badge/SMS-Twilio-F22F46?style=for-the-badge&logo=twilio&logoColor=white)](worker/app/services/twilio.py)
[![Supabase](https://img.shields.io/badge/DB-Supabase%20%2B%20pgvector-3ECF8E?style=for-the-badge&logo=supabase&logoColor=white)](backend/db/schema.rb)

[![CI](https://img.shields.io/badge/CI-GitHub%20Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)](.github/workflows/)
[![Doppler](https://img.shields.io/badge/Secrets-Doppler-3391FF?style=for-the-badge)](#environment-variables)
[![LaunchDarkly](https://img.shields.io/badge/Flags-LaunchDarkly-405BFF?style=for-the-badge&logo=launchdarkly&logoColor=white)](frontend/src/lib/launchdarkly.ts)
[![PostHog](https://img.shields.io/badge/Analytics-PostHog-F54E00?style=for-the-badge&logo=posthog&logoColor=white)](frontend/src/bootstrap.tsx)

&nbsp;

[Database ERD (draw.io)](https://drive.google.com/file/d/1s-qs11ZWJpzdzEh5p3yVJ0ymEkcFrYXt/view?usp=sharing)
&nbsp;·&nbsp;
[Worker tests README](worker/tests/README.md)
&nbsp;·&nbsp;
[Pull requests](https://github.com/omarelmalak/airier-guest-concierge/pulls?q=is%3Apr)

&nbsp;

**Contributors** &nbsp;·&nbsp; [@omarelmalak](https://github.com/omarelmalak)

</div>

&nbsp;

---

Hosts set up a property once (or import it from an Airbnb link). Guests then text a single number and get answers about Wi-Fi, check-in, house rules and local tips, in their own language, any time of day.

```text
guest SMS (Twilio)
 → worker stores text in conversation
 → Cohere embeds message (search_query)
 → pgvector: fetch exact answers + feature + freeform knowledge for this property
 → cosine rank in Python
 → route on top hit:
     exact     → host's stored answer verbatim (Google Translate if needed, no LLM)
     knowledge → Gemini + retrieved property bullets + last 5 turns
     general   → Gemini + last 5 turns only
 → reply via Twilio + stored in conversation
```

Scheduled **check-in / check-out messages** go out through the same Twilio path, dispatched by Celery Beat.

---

## Screenshots

### Host dashboard

![Properties dashboard](https://github.com/user-attachments/assets/01d4d221-956d-42ec-b2a8-9c65d07de448)

### Property details

| Header + AI status | Guests (AI access per reservation) |
| --- | --- |
| ![Property header](https://github.com/user-attachments/assets/ef0f492e-93e8-460c-aba5-634b1718715c) | ![Guests tab](https://github.com/user-attachments/assets/28379370-9bdc-4f5d-a4bf-0c131bcb438e) |

| Knowledge (amenities, rules, recommendations) | Exact answers |
| --- | --- |
| ![Knowledge tab](https://github.com/user-attachments/assets/1eed2fb5-d58d-402e-87b4-5b74dc3611ac) | ![Exact answers](https://github.com/user-attachments/assets/36729550-5298-46d5-b93e-2ef542dba395) |

### Import a property from an Airbnb link

| Paste a link | Gemini builds the property | Created |
| --- | --- | --- |
| ![Add property choice](https://github.com/user-attachments/assets/add9bee1-09d1-49f1-a406-d86de33fd4ed) | ![Import loading](https://github.com/user-attachments/assets/9b77238a-5340-41e2-859a-9f948196a1df) | ![Import success](https://github.com/user-attachments/assets/b4a537e2-f5aa-4873-9e0a-92a0dbaffb0c) |

### Guest SMS

| Scheduled check-in message | Inbound SMS + reply |
| --- | --- |
| <img src="https://github.com/user-attachments/assets/70e8639c-486f-4d9e-a40d-d5a9076e00d2" width="280" alt="Check-in message on phone"> | <img src="https://github.com/user-attachments/assets/30bf6090-5b26-4a98-9edc-4ad9220bbd2c" width="280" alt="Inbound SMS on phone"> |

### Retrieval in action

| Exact-answer match (`similarity=0.6392`) | French question → translated stored answer |
| --- | --- |
| ![Exact match log](https://github.com/user-attachments/assets/c66b71a9-94fc-4f38-ac71-d569201ba2d6) | ![French match log](https://github.com/user-attachments/assets/197feaee-868f-4255-a969-5839a4378f87) <br> ![French reply](https://github.com/user-attachments/assets/fba1cecf-11c2-413e-b872-32c42f698bde) |

### Multi-turn LLM reply (`make simulate-sms … interactive=1`)

![Simulated conversation](https://github.com/user-attachments/assets/cd4e7086-320e-4ecd-a617-2587d17b0f77)

---

## Table of contents

1. [Architecture](#architecture)
2. [How a guest message is answered](#how-a-guest-message-is-answered)
3. [Airbnb import](#airbnb-import)
4. [Database design](#database-design)
5. [Engineering practices](#engineering-practices)
6. [Performance](#performance)
7. [Repository layout](#repository-layout)
8. [Setup](#setup)
9. [Run locally](#run-locally)
10. [Simulate SMS (no Twilio)](#simulate-sms-no-twilio)
11. [Twilio webhook via ngrok](#twilio-webhook-via-ngrok)
12. [Tests](#tests)
13. [Environment variables](#environment-variables)
14. [Tech stack](#tech-stack)

---

## Architecture

```mermaid
flowchart LR
    Host([Host]) --> FE[React dashboard<br/>frontend/]
    FE -->|REST /api/v1| BE[Rails API<br/>backend/]
    BE -->|Cohere search_document<br/>embeddings on save| DB[(Supabase Postgres<br/>+ pgvector)]
    BE -->|Airbnb import| Gemini1[Gemini JSON]

    Guest([Guest phone]) <-->|SMS| Twilio
    Twilio -->|POST /receive_sms| Flask[Flask<br/>worker/]
    Flask --> Reasoner[reasoner.py]
    Reasoner -->|search_query| Cohere[Cohere]
    Reasoner --> DB
    Reasoner --> Gemini2[Gemini chat]
    Reasoner --> Translate[Google Translate]
    Beat[Celery Beat<br/>every 60s] --> RabbitMQ --> Celery[Celery worker]
    Celery -->|check-in / check-out| Twilio
    Celery --> DB
```

Worker internals: both guest touchpoints (inbound SMS and scheduled auto-messages) share the same controller, message processor and database layer.

![Worker architecture](https://github.com/user-attachments/assets/9d03f691-1356-4cb9-8b4f-fedee4134605)

---

## How a guest message is answered

```mermaid
flowchart TD
    SMS[Guest SMS] --> Store[Store text in conversation]
    Store --> Embed[Cohere embed<br/>search_query]
    Embed --> Fetch[knowledge_retrieval.py<br/>UNION ALL: exact + feature + freeform]
    Fetch --> Rank[rank_by_similarity<br/>cosine]
    Rank --> Top{Top hit}
    Top -->|source = exact<br/>score ≥ 0.50| Exact[Return stored answer<br/>translate if needed]
    Top -->|score ≥ 0.45 and<br/>context non-empty| Know[Gemini + property bullets<br/>+ last 5 turns]
    Top -->|otherwise| Gen[Gemini + last 5 turns]
    Exact --> Reply[Twilio reply]
    Know --> Reply
    Gen --> Reply
```

| Constant (`knowledge_ranker.py`) | Value | Role |
|---|---|---|
| `EXACT_THRESHOLD` | `0.50` | Route to the host's stored answer (compares to `question_embedding`) |
| `KNOWLEDGE_THRESHOLD` | `0.45` | Minimum top score to use the knowledge LLM path |
| `KNOWLEDGE_CONTEXT_INCLUSION_THRESHOLD` | `0.40` | Minimum score for a row to be included in the property context |
| `KNOWLEDGE_CONTEXT_TOP_N` | `4` | Max feature/freeform rows in the context |
| `MAX_CONVERSATION_TURNS` | `5` | History cap (up to 10 rows) for both LLM paths |

**What gets embedded (Rails, on save):**

| Source | Embedded text | Column |
|---|---|---|
| Exact answer | host's question | `exact_answers.question_embedding` |
| Feature | `"#{name}: #{description}"` | `knowledge_category_features.description_embedding` |
| Category freeform | `"#{category} additional info: #{description}"` | `property_knowledge_categories.description_embedding` |

All prompts live in [`llm_client.py`](worker/app/services/llm_client.py); [`reasoner.py`](worker/app/services/reasoner.py) only orchestrates.

---

## Airbnb import

```text
POST /api/v1/properties/import { link }
 → ListingFetcher        room id → listing JSON (public/mock-room-data/ today; Apify stubbed)
 → ListingLlmExtractor   Gemini + ListingImportPrompt (schema + feature/category UUID catalog)
 → GeminiSummaryExporter raw output → public/gemini-summaries/airbnb_{roomId}.json
 → ImportPayload         validate enums, UUIDs, times, timezone
 → PropertyImporter      Property + knowledge rows in one transaction (embedded on save)
```

| File (`backend/app/services/airbnb/`) | Role |
|---|---|
| `import_constants.rb` | Allowed enums + knowledge category / feature UUID catalog |
| `listing_fetcher.rb` | Airbnb URL → room id → listing JSON |
| `listing_import_prompt.rb` | Strict Gemini system prompt + output schema |
| `listing_llm_extractor.rb` | Calls Gemini, exports raw JSON, normalizes |
| `import_payload.rb` | Validates/normalizes LLM output into DB-safe attrs |
| `property_importer.rb` | End-to-end coordinator inside a DB transaction |
| `gemini_summary_exporter.rb` | Writes model output for traceability |

To test without a scraper, drop a listing JSON at `backend/public/mock-room-data/airbnb_{roomId}.json` (two samples are checked in) and import `https://www.airbnb.com/rooms/{roomId}`.

---

## Database design

<img width="955" alt="Database design" src="https://github.com/user-attachments/assets/5e90cbad-1fee-47ee-b50f-48d3f6b0e286" />

Editable source: [draw.io ERD](https://drive.google.com/file/d/1s-qs11ZWJpzdzEh5p3yVJ0ymEkcFrYXt/view?usp=sharing). Deleting a property cascades to its reservations, knowledge, exact answers and subscriptions.

---

## Engineering practices

```mermaid
flowchart LR
    T[AIR-N ticket] --> B[Branch<br/>AIR-N-short-slug]
    B --> PR[PR from template<br/>Frontend / Backend / Worker / Notes<br/>+ screenshots]
    PR --> L{PR title lint<br/>AIR-N: …}
    PR --> W{Worker tests<br/>unit + integration}
    L --> M[Merge to protected main]
    W --> M
    M --> D[Deploy on Render<br/>secrets from Doppler prod]
```

**Workflow**

| Practice | How |
|---|---|
| Ticket-driven branches | Every change starts from an `AIR-N` ticket on an `AIR-N-short-slug` branch |
| Protected `main` | Direct pushes are rejected; everything lands through a reviewed PR (18 PRs merged) |
| Structured PRs | [`PULL_REQUEST_TEMPLATE.md`](.github/PULL_REQUEST_TEMPLATE.md) splits changes by service (Frontend / Backend / Worker) plus Notes for env, schema and rollout changes; UI and pipeline PRs include screenshots or logs as evidence |
| PR title convention | [`pr-title.yml`](.github/workflows/pr-title.yml) enforces `AIR-<ticket>: <description>` on every PR |
| Automated review | Cursor review summaries (risk level + overview) on larger PRs |
| Codified conventions | [`.cursor/rules/airier-conventions.mdc`](.cursor/rules/airier-conventions.mdc) (architecture boundaries, thresholds, test rules) and [`design-rules.md`](.cursor/rules/design-rules.md) (UI tokens and patterns) |

**CI ([`worker-tests.yml`](.github/workflows/worker-tests.yml))**

- Runs on every PR and push to `main` that touches `worker/` (path filters keep unrelated PRs fast).
- **Unit tests** need no secrets and always run.
- **Integration tests** hit live Cohere + Postgres and assert the production route, top match and context for labeled guest questions; they fail if the right row ranks first but a threshold blocks the expected path.
- Guardrails: fails fast with a clear error if `COHERE_API_KEY` / `DATABASE_URL` secrets are missing, skips secret-dependent jobs on fork PRs, caches pip, and cancels superseded runs with `concurrency`.

**Configuration and release**

| Practice | How |
|---|---|
| Secrets management | **Doppler** projects per service (`backend`, `worker`, `frontend`) with separate `dev` / `prod` configs; every `make` target runs under `doppler run`, so no `.env` files are shared; `.env.example` files document required keys |
| Feature flags | **LaunchDarkly** `waitlist-landing-page-variant` flag switches the landing page between waitlist and standard variants, with separate Test and Production environments |
| Product analytics + errors | **PostHog** provider and error boundary at the app root |
| Deployment | Services deployed on **Render**, with production secrets and model settings mirrored from Doppler |
| Preview deploys | **Vercel** builds a preview of the frontend on every PR |

**Code and data design**

- **Separation of concerns:** `reasoner.py` only orchestrates; every prompt and Gemini call lives in `llm_client.py`; thresholds live in one module (`knowledge_ranker.py`).
- **Database-enforced integrity:** unique and check constraints, FK cascades, a limit of 3 AI-active reservations per guest enforced in the database and in the UI, and multi-table writes (Airbnb import, knowledge upserts) inside transactions.
- **Concurrency safety:** Celery late acks + `reject_on_worker_lost`, and Postgres advisory locks + a sent-state check so overlapping polls can't double-send a scheduled message.
- **Tenant scoping:** property, reservation, knowledge and exact-answer endpoints look records up through the signed-in host's properties, so hosts can't reach each other's data.
- **Embeddings on save:** a shared `EmbedsDescription` concern re-embeds only when the source text changes, and fails validation instead of saving a row without an embedding.
- **Mock-first development:** `make simulate-sms` runs the real pipeline with Twilio mocked; Airbnb import works from checked-in listing JSON; raw LLM output is exported to `public/gemini-summaries/` for traceability.
- **Defense against LLM output:** Gemini import output is validated against allowlisted enums and a fixed UUID catalog before anything is written.

---

## Performance

Measured with temporary scripts in [`docs/benchmarks/`](docs/benchmarks/). Reply latency covers embedding, ranking and the LLM or translation call. It excludes the DB read and the Twilio send. Runs: 15 per route, `gemini-3.1-flash-lite`, Dec 2026.

| Route | p50 | p95 |
|---|---|---|
| Exact answer (same language) | 486 ms | 550 ms |
| Exact answer (French → translated) | 705 ms | 748 ms |
| Knowledge (Gemini + property context) | 823 ms | 1,229 ms |
| General (Gemini only) | 1,028 ms | 1,735 ms |

| Step | Result |
|---|---|
| Rank + build context (Python) | ~2 ms p50 |
| Cohere query embedding | ~186 ms p50 |
| Airbnb import extraction (Gemini + validation) | 3.5–4.4 s per listing over 6 runs; all passed validation; 12–17 knowledge rows each |

---

## Repository layout

```text
airier-guest-concierge/
├── backend/                    ← Rails 8 API
│   ├── app/controllers/api/v1/ ← properties, knowledge, exact_answers, reservations, guests
│   ├── app/models/concerns/    ← EmbedsDescription (Cohere on save)
│   ├── app/services/airbnb/    ← Airbnb import pipeline
│   └── public/
│       ├── mock-room-data/     ← sample Airbnb listing JSON
│       └── gemini-summaries/   ← import LLM output
├── worker/                     ← Flask + Celery + Twilio
│   ├── app/services/
│   │   ├── reasoner.py         ← retrieve → rank → route
│   │   ├── llm_client.py       ← all Gemini prompts
│   │   ├── knowledge_ranker.py ← thresholds + build_context()
│   │   ├── cohere_embedder.py
│   │   ├── google_translate_localizer.py
│   │   └── database/           ← knowledge_retrieval, text, reservation, …
│   ├── scripts/simulate_sms.py
│   └── tests/                  ← unit + integration
├── frontend/                   ← React + Vite host dashboard
│   └── src/pages/              ← Properties, PropertyDetails, AddPropertyChoice, …
└── .github/workflows/          ← worker-tests, pr-title
```

---

## Setup

**Prerequisites:** Node 18+, Ruby 3.3.1 + Bundler, Python 3.10+, RabbitMQ (`brew install rabbitmq && brew services start rabbitmq`), and the [Doppler CLI](https://docs.doppler.com/docs/cli) (all secrets come from Doppler).

```bash
git clone https://github.com/omarelmalak/airier-guest-concierge.git
cd airier-guest-concierge

doppler login
(cd backend  && bundle install)
(cd frontend && npm install)
(cd worker   && make install-dev)
```

---

## Run locally

| Service | Command | URL |
|---|---|---|
| Backend | `cd backend && make dev` | `http://localhost:3000` |
| Frontend | `cd frontend && make dev` | `http://localhost:8080` |
| Worker (Flask + Celery + Beat) | `cd worker && make dev` | `http://localhost:5002` |

| Worker target | What it does |
|---|---|
| `make run-flask` | Flask on port `5002` (`/worker/v1/receive_sms`) |
| `make run-celery` | Celery worker (sends SMS) |
| `make run-beat` | Celery Beat — polls due check-in/out messages every 60s |
| `make run-ngrok` | Public tunnel to Flask using `NGROK_DOMAIN` |

---

## Simulate SMS (no Twilio)

Runs the real `MessageController` flow with Twilio mocked, so no credits are used. The guest phone must have an active reservation on the given property.

```bash
cd worker
make simulate-sms property_id=<property-uuid> phone="+15551234567" body="What's the WiFi?"
make simulate-sms property_id=<property-uuid> phone="+15551234567" interactive=1
```

`property_id` picks which reservation to use when the same phone is a guest at several properties.

---

## Twilio webhook via ngrok

1. `cd worker && make dev`
2. In another terminal: `make run-ngrok` (or `ngrok http 5002`)
3. In the Twilio console, set **A message comes in** to `POST https://<ngrok-domain>/worker/v1/receive_sms`
4. Text your Twilio number

---

## Tests

| Suite | Command | What it proves |
|---|---|---|
| Unit | `cd worker && make test` | `parse_embedding`, `rank_by_similarity`, `build_context` with fake vectors — no DB, Cohere or LLM |
| Integration | `cd worker && make test-integration` | Live Cohere + DB on a sample property; asserts the production route (exact / knowledge / general), top match and context |

Both suites run in CI on worker PRs (see [Engineering practices](#engineering-practices)); integration tests need the `COHERE_API_KEY` and `DATABASE_URL` repo secrets. Details in [`worker/tests/README.md`](worker/tests/README.md).

---

## Environment variables

Managed in Doppler (dev + prod configs).

| Variable | Used by |
|---|---|
| `DATABASE_URL` | backend, worker |
| `COHERE_API_KEY` | backend (document embeddings), worker (query embeddings) |
| `GEMINI_API_KEY`, `GEMINI_MODEL` (optional) | backend (Airbnb import), worker (replies) |
| `GOOGLE_TRANSLATE_API_KEY` | worker (exact-answer translation) |
| `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_FROM_NUMBER` | worker |
| `RABBITMQ_URL` | worker |
| `NGROK_DOMAIN` | worker (`make run-ngrok`) |
| `APIFY_API_TOKEN` | backend (live Airbnb scraping, not yet wired) |
| `SUPABASE_JWT_SECRET`, `WORKER_API_URL` | backend |
| `VITE_API_BASE_URL`, `VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY` | frontend |
| `VITE_GOOGLE_MAPS_API_KEY` | frontend (address autocomplete + timezone) |
| `VITE_LAUNCHDARKLY_CLIENT_SIDE_ID` | frontend (landing page variant flag) |
| `VITE_PUBLIC_POSTHOG_PROJECT_TOKEN`, `VITE_PUBLIC_POSTHOG_HOST` | frontend (analytics) |

---

## Tech stack

| Layer | Stack |
|---|---|
| Frontend | React 18, TypeScript 5, Vite 5, Tailwind 3, shadcn/ui, TanStack Query, React Router 6, Sonner, LaunchDarkly, PostHog |
| Tooling | GitHub Actions, Doppler, Render, Vercel previews, Cursor rules + review |
| Backend | Ruby 3.3.1, Rails 8.1, Puma, cohere-ruby, pgvector via a custom `Types::Vector` |
| Worker | Python, Flask, Celery + Beat, RabbitMQ, google-genai, Cohere, Google Cloud Translate, Twilio |
| Data | Supabase Postgres + pgvector, Supabase Auth |
