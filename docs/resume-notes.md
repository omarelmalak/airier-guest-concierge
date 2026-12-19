# Resume notes

Bullets and facts for describing Airier, each backed by code, a PR or a measured result. Measurements and scripts: [`benchmarks/`](benchmarks/).

## Resume bullets

Pick 4–5. Wording leans backend/AI; swap the last bullet for the practices one on infra-focused roles.

```latex
\resumeItem{Built \textbf{Airier}, a full-stack AI SMS concierge for short-term rentals (\textbf{Rails 8}, \textbf{React/TypeScript}, \textbf{Flask/Celery/RabbitMQ}, \textbf{Postgres + pgvector}), answering guest questions 24/7 over \textbf{Twilio} SMS.}

\resumeItem{Designed a \textbf{RAG router} that embeds guest texts with \textbf{Cohere multilingual} embeddings, ranks property knowledge in \textbf{2 ms}, and sends confident matches to the host's stored answer with \textbf{no LLM call}, at \textbf{486 ms} p50 vs. \textbf{1.0 s} for \textbf{Gemini} replies.}

\resumeItem{Added any-language support via \textbf{Google Cloud Translate}: foreign-language questions match English host Q\&A (\textbf{0.71} similarity on French) and return a \textbf{deterministic} translated answer in \textbf{705 ms} p50.}

\resumeItem{Replaced a \textbf{10-step} onboarding form with a \textbf{single Airbnb link}: a \textbf{Gemini structured-output} pipeline extracts the property and \textbf{12--17} knowledge entries in \textbf{\textasciitilde4 s}, validating every field against allowlisted enums and a fixed \textbf{UUID catalog} before a single-transaction write.}

\resumeItem{Automated check-in/out texts with \textbf{Celery Beat}, \textbf{late acks} and \textbf{Postgres advisory locks} to prevent duplicate sends, plus a mocked-\textbf{Twilio} simulator to exercise the full pipeline without sending real texts.}

\resumeItem{Ran the project with a production workflow: ticketed \textbf{AIR-N} branches into a protected \texttt{main} via \textbf{18} templated PRs, \textbf{GitHub Actions} enforcing PR titles and running \textbf{pytest} unit + live-API \textbf{integration} suites, \textbf{Doppler}-managed dev/prod secrets, and \textbf{LaunchDarkly} flags.}
```

### Where each number comes from

| Claim | Source |
|---|---|
| 2 ms rank, 486 ms / 705 ms / 823 ms / 1.0 s p50 | `benchmarks/reply_latency.py`, 15 runs per route, Dec 2026 |
| 0.71 French similarity | Screenshot in PR #16 (`similarity=0.7096`) |
| ~4 s import, 12–17 knowledge entries | `benchmarks/airbnb_import.rb`, 2 listings × 3 runs (3.5–4.4 s) |
| 10-step form | `STEPS` in `frontend/src/pages/AddProperty.tsx` |
| 18 PRs, all templated and merged | GitHub PR history through PR #18 |

**Interview caveats:**
- Latency excludes the DB read and the Twilio send. Describe it as reply-generation latency.
- Samples are small and were run on a laptop network with today's model, not the model used in May.

### Not claimable (no data)

- **Retrieval accuracy** (e.g. "X of 20 labeled questions routed correctly"). The labeled suite needs the snapshot property's embeddings, and the Supabase project is closed.
- **Any queue-hardening metrics:** webhook p95, kill -9 loss, duplicate rate, DLQ or outage delivery, scheduler-queue latency. None of that was built or measured. Inbound SMS is handled synchronously in the Flask webhook, and retries use a fixed 30 s delay.

## Engineering practices (verified)

**Workflow**
- `AIR-N` ticket → `AIR-N-short-slug` branch → PR → protected `main` (direct pushes are rejected).
- `PULL_REQUEST_TEMPLATE.md` with Frontend / Backend / Worker / Notes sections. All 18 PRs use it, and Notes record env, schema and rollout changes.
- Screenshots or logs attached as evidence on UI and pipeline PRs (37 images across 12 PRs).
- `pr-title.yml` enforces `AIR-<ticket>: <description>`.
- Cursor automated review summaries (risk level + overview) on PRs #1, #2 and #5.
- Conventions codified in `.cursor/rules/` (architecture boundaries, thresholds, test rules, UI design tokens).

**CI** (`worker-tests.yml`)
- Unit tests on every worker PR and push to `main`; no secrets needed.
- Live Cohere + Postgres integration tests that assert the production route, not just ranking.
- Guardrails: path filters, secret-presence check with clear errors, fork-PR guard, pip cache, concurrency cancel.

**Config and release**
- Doppler projects per service with `dev` / `prod` configs; all `make` targets wrap `doppler run`; `.env.example` documents keys.
- LaunchDarkly `waitlist-landing-page-variant` flag with separate Test / Production environments (PR #12).
- PostHog analytics + error boundary at the app root.
- Render deploys, with production secrets mirrored from Doppler (PRs #12, #14).
- Vercel preview deployment of the frontend on every PR.

**Code and data**
- `reasoner.py` orchestrates only; all prompts live in `llm_client.py`; thresholds live in one module.
- DB constraints (unique, check, FK cascade), a limit of 3 AI-active reservations per guest enforced in the DB and UI, and transactions for multi-table writes.
- Late acks + `reject_on_worker_lost`; advisory locks + sent-state check against double sends.
- Embeddings computed on save, recomputed only when source text changes; a failed embed fails validation.
- Mock-first dev: Twilio-mocked simulator, checked-in Airbnb listing JSON, raw LLM output exported for traceability.
- LLM import output validated against allowlists and the UUID catalog before writes.

## Known gaps (worth fixing before calling them strengths)

| Gap | Detail |
|---|---|
| JWT signature not verified | `Api::V1::ApplicationController` calls `JWT.decode(token, nil, false)`, so any well-formed token is accepted. It should verify against the Supabase JWT secret / JWKS. |
| Backend CI never runs | Brakeman, bundler-audit, RuboCop and Dependabot config live in `backend/.github/`, but GitHub only reads the repo-root `.github/`. |
| Integration CI depends on a closed DB | `DATABASE_URL` points to the closed Supabase project, so the integration job will fail on the next worker PR. Re-seed a DB or gate the job. |
| Guests API not host-scoped | `GuestsController` looks guests up by id only. |
| No frontend checks in CI | No lint, typecheck or tests run for `frontend/`. |
| Build artifacts committed | 45 `__pycache__` / `celerybeat-schedule` files are tracked. |
| Inbound SMS is synchronous | The webhook does embed + LLM + Twilio inline. Twilio's 15 s timeout is the risk; moving it onto Celery is the natural next step. |
