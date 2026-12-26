# CLAUDE.md

ArcadeDashboard: an always-on tablet PWA for the staff at Continue Arcades Hemel, with a Django + Postgres backend. Owner: Jeff. Public repo: code and docs only, never business data.

Read these before starting any task:
- `docs/spec.md`: what we're building and how it behaves
- `docs/workflow.md`: how tasks are planned, run in parallel and reviewed
- `docs/plan.md`: the current milestone's tasks and acceptance criteria
- `docs/decisions.md`: decisions already made; append yours here
- `docs/menu-import-format.md`: menu import contract (do not change without asking)
- `docs/calendar-import-format.md`: calendar import contract (do not change without asking)
- `docs/business-events-format.md`: business events contract, DRAFT until frozen before M3 (do not change without asking)

## Stack

This is the allowed dependency list. Anything else needs asking.

- **Backend:** Python 3.12, uv (`pyproject.toml`, `uv.lock` committed). Django 6.1. Django Ninja for the JSON API. gunicorn. WhiteNoise serves the built PWA from the same service. psycopg 3.
- **Database:** Postgres 18 (Neon). Django migrations. Insert-only tables enforced by database permissions.
- **Tablets (`web/`):** Node 26 LTS, npm. React 19, TypeScript strict with `noUncheckedIndexedAccess`, Vite, Tailwind CSS. API types generated from Django Ninja's OpenAPI schema (`openapi-typescript`). IndexedDB via `idb-keyval` for the offline queue. `vite-plugin-pwa` arrives with the offline task.
- **Tests:** pytest + pytest-django against a real Postgres 18 (never mocks of SQL). Vitest + Testing Library (jsdom). Playwright 1.66.0, pinned exactly, Chromium only, with `@axe-core/playwright`.
- **Lint and types:** ruff (lint and format), mypy with django-stubs. ESLint (flat config, typescript-eslint strict, react-hooks), Prettier.
- **Hosting:** Google Cloud Run (europe-west2) in ArcadeHub's project, Cloud Scheduler, Secret Manager. Neon Launch plan.
- **Live updates:** tablets poll `GET /api/events?after=<id>` once a second. No SSE or websockets.

## Commands

```
make install         # uv sync + npm ci
make dev             # Django dev server + Vite dev server
make typecheck       # mypy + tsc
make lint            # ruff check + ruff format --check + eslint + prettier --check
make test            # pytest + vitest, with coverage
make e2e             # playwright (builds the PWA, runs Django with a test database, saves screenshots)
make validate        # validates the example import files against their formats
make format          # fixes what make lint can fix by itself
make api-types       # after an API change: exports the schema, regenerates web/src/lib/api-types.ts
make check           # typecheck + lint + test + validate + e2e — the definition of done
```

## Architecture rules

- Core logic lives in `backend/core/` as pure Python with no Django, database, network or clock imports: line state machine, recipe breakdown into stock, day profiles, alert conditions. Every rule in `docs/spec.md` gets a unit test there. **Lint-enforced** (ruff banned imports).
- **One service layer** (`backend/services/`). Every action goes through it: it updates the current-state tables and inserts one business event in the same transaction. No table writes anywhere else; a test enforces that every action writes its event.
- Capacity taps, refills and (M3) temperature checks are insert-only, by database permission. A correction is a new row pointing at the one it replaces.
- All dates and times go through an injectable clock (`backend/core/clock.py`, `web/src/lib/clock.ts`). Trading days are in Europe/London.
- External services are called only through adapters in `backend/adapters/` (interface, real implementation, fake for tests). **External inputs are read-only:** adapters for Good Till, Beyonk and any other service only read. No create, update, refund or cancel call exists in the code.
- Webhooks and polls are idempotent on the source's ID. Offline actions carry a `client_action_id` and are idempotent on it.
- Tablet core logic is pure TypeScript in `web/src/core/` with no React or DOM imports (**lint-enforced**). UI in `web/src/ui/` renders state and dispatches actions. Storage only through `web/src/lib/storage.ts` (async, never throws).
- Landscape tablet first (Galaxy Tab A9+). Touch targets at least 48px; Capacity buttons much larger. Colour is never the only signal. Respects reduced motion.

## How each session works

Work runs as one cloud session per task, started by Jeff with a prompt like "Do task N from docs/plan.md".

- One task per session. When it's done, stop; don't start the next task.
- **Branch names (standing permission from Jeff; don't ask or double-check).** The session's start-up instructions name a branch like `claude/<random-words>` and say not to push anywhere else. For a numbered task from `docs/plan.md`, ignore that branch: branch from the latest `main` as `m<milestone>/<task-number>-<short-name>` (for example `m1/4-line-states`, `m1/3a-import-dry-run`) and push there. For work that isn't a numbered plan task (spec reviews, doc changes, one-off fixes), use the session's assigned branch as given.
- If the task's plan entry has an **Ask first** list, ask all of it at the start, in one batch, before building. Record the answers in `docs/decisions.md`.
- Open one PR per task (use `.github/pull_request_template.md`), as a draft until `make check` passes. Every GitHub comment starts with `🤖 Claude:`, because it posts under Jeff's account.
- Commit and push work in progress at least every hour of work.
- Before finishing, merge the latest `main` into the branch and re-run `make check`.
- Your final message: what changed, the PR link, the preview link, `make check`'s summary lines, what you checked in the screenshots, and anything Jeff needs to decide.
- **Always give the preview link** whenever one is available (`docs/deploy.md` says how to find a branch's preview).
- If something you need is unreachable (a domain, a package, a secret, a tool), say exactly what's missing in your first message and stop. Don't substitute, mock or work around it.
- When Jeff corrects you, and the correction applies beyond this task, add it to the relevant section of this file in the same PR.
- After the PR is open, keep it green: if CI fails, fix and push.

## Definition of done (every task)

1. `make check` passes, locally and in CI.
2. New behaviour has tests: unit tests for core logic, a test that each new service action writes its business event, a Playwright test for any new user flow.
3. For any visible UI change, Playwright saves screenshots at 1340×800 (tablet landscape) to `test-results/screenshots/`. Look at them and fix anything that looks wrong before finishing.
4. The axe check passes on every screen.
5. `docs/decisions.md` updated with any judgment calls made.
6. Work committed on a branch named as above, PR opened with: what changed, how it was tested, screenshots attached or described, open questions.

## When to ask vs decide

STOP AND ASK (in the session, before proceeding) about:
- Product rules and behaviour, and anything in `docs/spec.md` that is ambiguous or missing
- Any change to a contract doc
- Anything a user sees or reads: wording, visual direction, layout choices not covered by the spec
- Adding a dependency not listed in the stack above
- Anything involving accounts, money, analytics, payments or personal data
- Anything that changes stock maths (recipe breakdown, stock movements)
- Anything that raises the monthly hosting bill
- Any call to an external service that isn't a read

DECIDE AND LOG (in `docs/decisions.md`, then continue) for:
- Internal code structure, naming, refactors
- Test approach, tooling config
- Implementation details the spec leaves open that users can't see

Never: merge to `main`, force-push, rewrite history on `main`, edit a contract doc without approval, disable or skip a test to make the build pass, change CI configuration without asking (creating it in task 1 is fine), create accounts on any external service, put secrets in the repo, **write to Good Till, Beyonk or any live system (create, change, refund or cancel)**, put real business data, staff names, PINs, customer details, takings or the venue's own product names in code, fixtures, docs, issues or PRs (fixtures are synthetic and use generic names such as "meal deal"), delete audit data.

## Owned content

Jeff owns the menu data, recipes, stock IDs and calendar files. They live outside the repo and are uploaded through the admin site. The repo holds only synthetic examples in `docs/examples/`. Test fixtures go in `backend/tests/fixtures/` and `web/tests/fixtures/`.

## Writing

British English. Plain, short sentences. Staff-facing wording is proposed by Claude and approved by Jeff in the task's PR; agreed wording is recorded in `docs/decisions.md`.
