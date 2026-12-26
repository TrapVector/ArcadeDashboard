# Decisions log

Append-only. Newest at the bottom. Claude adds an entry for every judgment call made under "decide and log" in `CLAUDE.md`, and records Jeff's answers to questions ("Task 5: Jeff's answers on …"). Jeff adds entries for product decisions.

To change a decision, add a new entry that says which one it replaces. Don't edit old entries, except to strike through text that's no longer true.

This file merges with `merge=union` (see `.gitattributes`): when a session merges `main` into its branch, entries added on both sides are kept. GitHub's web conflict check ignores that setting, so sessions merge `main` locally before finishing. Always append at the very end.

Format:

```
## YYYY-MM-DD — short title
- **Context:** what prompted the decision
- **Decision:** what was chosen
- **Alternatives:** what else was considered
- **Who:** Jeff / Claude (task #, PR link)
- **Revisit if:** the condition that would reopen it
```

---

## 2026-12-16 — Started from the project seed
- **Context:** Milestone 0 setup of ArcadeDashboard.
- **Decision:** Start from the Claude project seed, version 0.1.0, following `seed/m0-playbook.md`. `docs/brief.md` (design review of 15–16 Dec 2026) is the input; its decisions are carried into the spec and this log.
- **Alternatives:** None considered.
- **Who:** Claude (M0 stage 0)
- **Revisit if:** Not applicable.

## 2026-12-16 — Cloud environment allows the Good Till docs
- **Context:** The brief links the Good Till webhook and API docs, which the default cloud network blocked.
- **Decision:** Added `apidoc.thegoodtill.com` and `support.thegoodtill.com` to Jeff's Default cloud environment allowlist (Jeff approved). ArcadeHub is public and readable without changes.
- **Alternatives:** Reading the docs through Jeff's desktop browser.
- **Who:** Jeff approved; Claude proposed (M0 stage 0)
- **Revisit if:** Stage 7 defines a dedicated environment for this repo; move the hosts there.

## 2026-12-16 — Stage 0: Jeff's working preferences
- **Context:** M0 stage 0 questions.
- **Decision:** Jeff is the product owner and reviewer; Claude writes all the code (Jeff reads the Python and skims the TypeScript). A few hours a week of review, at most two sessions at once. Questions come 3 to 5 at a time with a recommendation each. British English, plain and short, for docs and staff-facing text. Nobody else is named in the docs, because the repo is public.
- **Alternatives:** Larger question batches; more parallel sessions.
- **Who:** Jeff (all as Claude recommended)
- **Revisit if:** Review time or trust in parallel sessions changes.

## 2026-12-16 — Stage 1: vision and goals
- **Context:** M0 stage 1 questions.
- **Decision:** Hosting budget £20–30 a month, unified with Jeff's other projects (ArcadeHub) where possible to pool resources. M1 optimises for getting onto the bar tablet fast and learning from real shifts, not polish; no fixed date, as soon as possible. A good experience: orders are clear, kitchen prep is smooth, nothing gets in the staff's way, and the tablet doesn't feel like extra work. M1 buy-in measure: 2 weeks of normal trading with no chasing for uptake and tracked stock levels matching stock takes.
- **Alternatives:** A fixed launch date (February half term).
- **Who:** Jeff
- **Revisit if:** Hosting costs exceed the budget.

## 2026-12-16 — Stage 2: profiles
- **Context:** M0 stage 2. The app is a React/TypeScript tablet PWA plus a Django + Postgres service.
- **Decision:** Use the seed's `web-app` profile for the PWA, with Google Cloud hosting instead of its Cloudflare default, and `generic` as the base for the Django service (the seed has no backend profile yet; noted as seed feedback).
- **Alternatives:** `generic` alone.
- **Who:** Jeff
- **Revisit if:** A backend profile is added to the seed.

## 2026-12-16 — M1 success measure; stock accuracy moves after M2
- **Context:** In M1 only till sales and refills are recorded; party food arrives in M2, so stock takes can't match until then.
- **Decision:** M1 success is 2 weeks of consistent use of both trackers (Capacity, Quick tracker) and filled-in order details, with no chasing. The stock-take match becomes a measure after M2. The match tolerance is postponed (spec O1).
- **Alternatives:** Measure only items party food doesn't use; measure only party-free weeks.
- **Who:** Jeff
- **Revisit if:** M2 is re-scoped.

## 2026-12-16 — Spec batch 1: till sales
- **Context:** M0 stage 3, batch 1.
- **Decision:** As automatic as possible: staff are only interrupted when they need to act. Lines with no station and no choices are served and closed automatically. Every till product must be mapped; an unmapped product is an error logged for a Manager, never blocking staff. Till refunds void lines automatically where Good Till allows. A Manager sets staff PINs (the POS Pro ones). Tablets are landscape and touch only.
- **Alternatives:** Staff set their own PIN with a one-off code; staff tap every line.
- **Who:** Jeff
- **Revisit if:** Good Till's events can't support automatic voids (E1).

## 2026-12-16 — Spec batch 2: prep, kitchen, end of day, outages
- **Context:** M0 stage 3, batch 2, and O3.
- **Decision:** Buzzer numbers are entered with the details. The kitchen chimes once per new order; the repeat chime can be turned on or off and its delay is a setting (default on, 2 minutes). Lines age amber at 5 minutes and red at 10 (settings). M1 has a "still open" end-of-day view with no sign-off. Taps, details and prep actions queue on the tablet through short outages from M1. Unmapped products, once mapped, are back-filled (O3).
- **Alternatives:** Chime once only; sign-off step in M1.
- **Who:** Jeff (as recommended, plus the repeat-chime toggle)
- **Revisit if:** Staff find the chime or colours noisy after a few shifts.

## 2026-12-16 — Spec batch 3: Capacity, Quick tracker, menu import
- **Context:** M0 stage 3, batch 3.
- **Decision:** Capacity is two big +1/−1 buttons, nothing more. No automatic reset: the Shift Lead closes out the day, dropping any left-over count. Quick tracker has every refill as its own top-level one-tap button (popcorn refill, two slushie flavour refills, new bag, new cup), not combined events. Menu, recipes, stock items and mappings load from one repeatable import format; the stock sheet stays master.
- **Alternatives:** A "+5" button; automatic reset at closing time; refill-plus-extras as one event; entering the menu by hand.
- **Who:** Jeff
- **Revisit if:** Staff find the tracker buttons crowded.

## 2026-12-16 — Spec batch 4: slushie flavours, close-out, capacity, data
- **Context:** M0 stage 3, batch 4.
- **Decision:** Slushie flavour per bowl is configurable and tied to a stock item, so refills are disambiguated by flavour. Closing the day is blocked until every line is served or voided. Capacity warnings change colour and icon, no sound. The capacity graph compares with the last day of the same day profile as ArcadeHub (term-time weekday; weekend or holiday weekday). Nothing is deleted: audit data; staff are deactivated.
- **Alternatives:** Two fixed flavour buttons; same-weekday-last-week comparison.
- **Who:** Jeff
- **Revisit if:** More slushie bowls or new refillable products arrive.

## 2026-12-17 — Calendar is first-class; day profiles from an ArcadeHub CSV
- **Context:** Spec O4 (where school periods come from), and Jeff's request for staff notes on future days.
- **Decision:** Day profiles load from a calendar CSV that Claude generates from ArcadeHub, to start; a sync from ArcadeHub later, without a strict dependency. The calendar becomes a first-class concept like orders, with a calendar module (day and week views, staff notes); later milestones hang bookings, prep tasks and checks off it.
- **Alternatives:** A live read from ArcadeHub (strict dependency); manual entry of term dates.
- **Who:** Jeff
- **Revisit if:** Term dates change often enough that the CSV goes stale.

## 2026-12-17 — Calendar notes (O5)
- **Context:** Spec O5.
- **Decision:** Calendar is in M1. Notes aren't owned: anyone signed in can edit, each edit is a new version, only the latest shows, anyone can view history. Notes are archived, hidden by default, shown with a filter. A "Today" widget shows today's notes. Notes are text plus optional time.
- **Alternatives:** Author or Manager only can edit.
- **Who:** Jeff
- **Revisit if:** Notes get edited carelessly.

## 2026-12-17 — Spec review, round 1
- **Context:** M0 stage 3, spec review round 1 (O6–O10).
- **Decision:** Lines split into per-station parts (R2a). Partial refunds void matching lines, alerting if ambiguous (R6). Managers use a username and password for the admin site (R10a). Tablets are registered once by a Manager with a revocable device credential (R10b). 10-second undo on taps; closing the day needs a Shift Lead or Manager PIN and held lines block it (R9, R18).
- **Alternatives:** As listed in the spec questions.
- **Who:** Jeff (all as Claude recommended)
- **Revisit if:** Not applicable.

## 2026-12-17 — Spec review, round 2: the till is the only source of orders and voids
- **Context:** M0 stage 3, spec review round 2 (O11–O14).
- **Decision:** Hold is temporary and needs no reason. Voids come only from the till, never the tablet, to keep one source of truth. Only the till creates orders in M1 (staff food is discounted on the till); instead of a manual order button, the server polls Good Till for sales and refunds it hasn't received. Staff can correct a choice until close-out, then only a Manager. Substitutions mark the original line and add a new one.
- **Alternatives:** Tablet voids with reasons; a manual "new order" button.
- **Who:** Jeff
- **Revisit if:** Good Till's API can't list recent sales and refunds (E1).

## 2026-12-17 — Stage 4: import formats and data ownership
- **Context:** M0 stage 4, contracts.
- **Decision:** The menu import starts from a POS Pro product export (CSV), which the stock system ("Continue Hemel – Stock System") enriches with recipes and stock IDs; the stock system's output is what this app imports, in a documented format. The calendar import uses ArcadeHub's calendar view columns. Real menu data and exports stay with Jeff; the repo holds only synthetic examples of each format.
- **Alternatives:** A separate menu sheet just for this app.
- **Who:** Jeff
- **Revisit if:** The stock system is unified with this app.

## 2026-12-17 — Stage 4: formats agreed; product names kept generic
- **Context:** Jeff's review of the stage 4 drafts.
- **Decision:** Menu and calendar import formats are v1. Recipes are authored as 7 tabs in the stock system; till products match on POS Pro's `product_id` (to confirm in E1 that Good Till sale lines carry it). Business events stay DRAFT until frozen before M3. Docs, examples and code use generic product names ("meal deal"), never the venue's own product names, which live only in the menu data.
- **Alternatives:** Not applicable.
- **Who:** Jeff
- **Revisit if:** E1 shows sale lines use a different product key.

## 2026-12-18 — Stage 5: tech stack
- **Context:** M0 stage 5. Versions and prices checked on 2026-12-17 (PyPI, npm, nodejs.org, cloud.google.com/run/pricing, neon.com/docs/introduction/plans).
- **Decision:**
  - Backend: Django 6.1, Python 3.12, uv (as ArcadeHub). JSON API with Django Ninja (typed; OpenAPI types generated for TypeScript). Served by gunicorn (WSGI); static PWA served by the same service (WhiteNoise), one origin.
  - Database: Postgres 18 on Neon, a new project in Jeff's Neon organisation, which moves to the Launch plan (Free pauses at 100 CU-hours/project; this app needs roughly 90–180 a month). Direct connection for migrations, pooled for the app.
  - Tablets: React 19, TypeScript strict, Vite, Tailwind, Node 26 LTS, npm. Offline queue in IndexedDB behind one storage module. vite-plugin-pwa when the offline task needs it.
  - **Live updates by polling once a second against the business-event cursor, replacing SSE** (brief). SSE on Cloud Run bills every second a connection is open: about $27/month for 12-hour days, versus about $0–2 for polling. Polling also works through Neon's pooler and catches up after outages.
  - Tests and checks: pytest + pytest-django against a real Postgres 18, Vitest + Testing Library, Playwright 1.66 (pinned exactly, Chromium), ruff, mypy with django-stubs, ESLint, Prettier. One `make check`.
  - Hosting: one Cloud Run service in europe-west2, in ArcadeHub's Google Cloud project; Cloud Scheduler for the Good Till reconciliation poll; Secret Manager for secrets.
  - Estimated cost: about $10–17/month, mostly Neon.
- **Alternatives:** SSE (cost); Django REST Framework (more mature, untyped, wordier); Cloud SQL (similar price, new to Jeff); Python 3.13.
- **Who:** Jeff (all as Claude recommended)
- **Revisit if:** Polling latency feels slow on the tablets, or Neon or Cloud Run prices change.

## 2026-12-18 — Stage 6: workflow and rules
- **Context:** M0 stage 6.
- **Decision:** Every PR gets a preview (tagged Cloud Run revision plus a Neon branch with synthetic data, unlisted, PIN-locked). Screenshots at the tablet's landscape size. Jeff reviews the preview, screenshots and PR description, and reads the diff for the service layer, migrations, events and formats. Ask first, beyond the defaults: stock maths, anything that raises the monthly bill, any non-read call to an external service. Never: write to Good Till, Beyonk or any live system; real business data, staff names or venue product names in the repo; delete audit data. **Every input stream from an external service, above all anything with financial data, is read-only, without exception (Jeff stressed this).** Strongest model for the state machine, service layer and events, offline queue, and contract changes. Up to two sessions at once.
- **Alternatives:** No previews (screenshots only).
- **Who:** Jeff
- **Revisit if:** Preview cost or set-up proves heavy.

## 2026-12-18 — Project CLAUDE.md drafted beside the seed's
- **Context:** The playbook drafts the project `CLAUDE.md` in stage 6, but the seed's `CLAUDE.md` must stay in place so a resumed M0 session still finds the playbook.
- **Decision:** Draft it as `CLAUDE.project.md`; stage 10 moves it over `CLAUDE.md`.
- **Alternatives:** Replace `CLAUDE.md` now.
- **Who:** Claude
- **Revisit if:** Not applicable.

## 2026-12-18 — Stage 7: before you start
- **Context:** M0 stage 7.
- **Decision:** Claude created the personal cloud environment `arcadedashboard` (Jeff approved the settings). Jeff protects `main` before task 1. E1 (Good Till API, read-only) is a task in the plan; Jeff believes the login already works. Google Cloud: Jeff runs one reviewed bootstrap script in Cloud Shell (APIs, service accounts, a WIF provider for this repo in ArcadeHub's existing pool); everything after that is automated by GitHub Actions. Jeff provisions secrets. Neon moves to Launch with a new London project. Cloud sessions only; no local set-up guide.
- **Alternatives:** Giving cloud sessions a Google Cloud key to run gcloud directly (rejected: a powerful long-lived credential in the environment); Jeff clicking through the console.
- **Who:** Jeff; Claude for the Cloud Shell approach
- **Revisit if:** The bootstrap needs re-running often.

## 2026-12-18 — Stage 8: roadmap
- **Context:** M0 stage 8.
- **Decision:** M1 is the brief's scope plus the calendar; it ends with a go/no-go on whether staff fill in every detail without chasing. M2 bookings and prep (E2, E3 first), then the stock-accuracy check; M3 food safety and the ArcadeHub feed. E1 runs early in M1, before the till tasks.
- **Alternatives:** Food safety before bookings.
- **Who:** Jeff (all as Claude recommended)
- **Revisit if:** The M1 go/no-go fails.

## 2026-12-26 — Stage 9: M1 plan agreed
- **Context:** Jeff's review of the M1 plan.
- **Decision:** Order, sizes and "Done when"s agreed. PWA install and kiosk set-up move up to task 7 (after deploy and the shell), so the app can be tested in situ as early as possible; the last task becomes go-live only. 15 tasks.
- **Alternatives:** PWA and kiosk at the end.
- **Who:** Jeff
- **Revisit if:** Not applicable.

## 2026-12-26 — Brief retired
- **Context:** M0 stage 10.
- **Decision:** `docs/brief.md` is deleted; its content now lives in the spec (§1–§9a), roadmap, decisions and import formats. Its staff naming notes (the venue's names for products) are deliberately not carried into the repo: they belong in the menu data (decision of 2026-12-17).
- **Alternatives:** Not applicable.
- **Who:** Claude
- **Revisit if:** Not applicable.

## 2026-12-26 — Milestone 0 complete
- **Context:** M0 stage 10; `bash seed/check.sh` passed (15 M1 tasks).
- **Decision:** Milestone 0 is complete. Profiles: `web-app` (tablet PWA, hosting changed to Google Cloud Run) on a `generic` base (Django service). Seed version 0.1.0. Contracts: menu import v1, calendar import v1, business events DRAFT (frozen before M3). Left open: spec O1 (stock-match tolerance, blocks the check after M2). Experiments E1 (M1 task 3), E2 and E3 (start of M2). `seed/` deleted.
- **Alternatives:** Not applicable.
- **Who:** Claude, with Jeff's agreement at each stage
- **Revisit if:** Not applicable.

## 2026-12-26 — Task 3: what the till tasks rely on from Good Till
- **Context:** Experiment E1, from Good Till's documentation. Details and evidence in `docs/research/e1-goodtill.md`. Live confirmation is pending Jeff's run of the probe script.
- **Decision:**
  - A webhook only says "look at this sale". The server fetches the sale by ID, and builds that URL itself.
  - Webhooks aren't signed: check the fixed `Verification-Token` header.
  - The reconciliation poll re-reads the whole trading day, voids included, because Good Till documents no "changed since" filter. The documentation lists no refund event, so refunds rely on the poll until a live refund shows otherwise.
  - The adapter keeps only the fields it needs, because sales can hold customer and card details. It never calls the staff list, which includes till passcodes.
- **Alternatives:** Polling only the last few minutes (misses late uploads and later voids).
- **Who:** Claude (task 3)
- **Revisit if:** The live results differ from the documentation.

## 2026-12-26 — Till sales arrive by polling, not webhooks
- **Context:** The webhook page in the POS Pro back office didn't load for Jeff, and Good Till sets webhooks up for the whole store. Jeff won't pursue that during development.
- **Decision:** No webhooks. A quick check of Good Till every 15 seconds and a full check of the trading day every 5 minutes, triggered by the tablets while they are on. Estimated delay from payment to tablet: about 25 seconds, 50 at worst. The tablets show when the till hasn't been read for 2 minutes (R6c). Estimated cost: $2 to $3 a month before free allowances. Cloud Scheduler is dropped, as nothing else in M1 uses it. Task 11 now also depends on task 8, because the tablets trigger the checks. This replaces the webhook, `Verification-Token` and "whole trading day each time" points in today's task 3 entry, the 3-minute poll in the plan, and Cloud Scheduler in the stage 5 stack.
- **Alternatives:** Cloud Scheduler once a minute (about 50 seconds, 95 at worst); waiting for webhooks.
- **Who:** Jeff (as Claude recommended)
- **Revisit if:** Good Till adds a rate limit, webhooks become available, or the delay bothers staff.

## 2026-12-26 — Task 3: Good Till live results
- **Context:** Jeff ran the E1 probe against the live outlet.
- **Decision:** The till tasks can rely on polling `GET /external/get_sales_details` alone: it has the lines, product IDs, till and staff names, voids and refunds. A refund is a separate `COMPLETED` sale whose metadata holds `original_sale_id`; its lines match the original's by `product_id`, and lines without one go to the "staff pick" alert (R6). A void of a sale we never saw creates nothing. Still open: whether `product_id` matches the POS Pro export.
- **Alternatives:** Fetching each sale separately (not needed); watching the original sale for refunds (it doesn't change).
- **Who:** Claude (task 3), from Jeff's run
- **Revisit if:** The product IDs don't match the export, or Good Till changes its responses.

## 2026-12-26 — Task 1: scaffold choices
- **Context:** M1 task 1. Implementation details the plan leaves open.
- **Decision:**
  - No admin site, sessions or user table yet. Task 4 chooses the user model, which is hard to change once a database has been migrated with it.
  - TypeScript stays on 5.9: `openapi-typescript` supports only 5.x, and `typescript-eslint` nothing from 6.1 on.
  - Tests start their own private Postgres 18 on a Unix socket and remove it afterwards; GitHub Actions passes `TEST_DATABASE_URL` for its service instead. `make dev` and `make e2e` use the same helper (`backend/testing/`), so `make dev` starts with an empty database each time.
  - `/api/health` doesn't touch the database, so an uptime check never keeps Neon awake.
  - The API schema (`web/openapi.json`) and the types generated from it are committed; `make check` fails if either is out of date. The API's docs pages are switched off.
  - "Core is pure" is enforced three ways: ruff and ESLint bans, each with tests that lint code breaking the rule, and a second TypeScript check of `web/src/core/` with no browser or Node types.
  - Only the two clock files may read the time, enforced by lint everywhere else.
  - `scripts/cloud-setup.sh` also installs Node 26, because the cloud machine's own Node is 22.
- **Alternatives:** Django's default user table now, replaced later; TypeScript 6 or 7 with overridden peer dependencies.
- **Who:** Claude (task 1)
- **Revisit if:** `openapi-typescript` supports a newer TypeScript; `make dev` needs data that survives a restart.
