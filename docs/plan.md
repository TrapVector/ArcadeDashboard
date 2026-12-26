# M1 plan — Till orders and trackers on the tablets

Goal: staff use the bar and kitchen tablets on every shift: till orders arrive by themselves, staff fill in what was handed over, the kitchen gets its orders without shouting, and capacity and refills are one tap each.

Rules for every task: follow `CLAUDE.md` (definition of done, ask vs decide). One task = one session = one branch = one PR. Do tasks in order unless marked *(parallel ok)*. Branch names: `m1/<task-number>-<short-name>`. Tasks marked **Strong model** use the strongest model (`docs/workflow.md`).

All tasks are unblocked by M0: `docs/spec.md`, `docs/menu-import-format.md` (v1) and `docs/calendar-import-format.md` (v1) were agreed on 2026-12-17; `docs/business-events-format.md` is DRAFT, so tasks may add event types there, with Jeff's approval in the PR.

---

### 1. Scaffold and CI
**Depends on:** nothing. **Touches:** the whole repo.
- `backend/`: Django 6.1 project on Python 3.12 with uv; Django Ninja mounted at `/api/` with a health endpoint; settings from environment variables; `backend/core/` (pure, with ruff banned-imports enforcing no Django, DB, network or clock imports), `backend/core/clock.py`, `backend/services/`, `backend/adapters/` with a README stating the adapter and read-only rules.
- Test Postgres fixture: each run gets a fresh database on a local Postgres 18 server (as ArcadeHub's `tests/conftest.py` does), with a test that fails if the server's major version isn't 18.
- `web/`: Vite + React 19 + TypeScript strict, Tailwind, ESLint, Prettier, Vitest, Playwright 1.66.0 pinned exactly; `web/src/core/` (lint: no React or DOM), `web/src/lib/storage.ts` (async, never throws), `web/src/lib/clock.ts`; OpenAPI → TypeScript type generation.
- `Makefile` with every command in `CLAUDE.md`; `make check` passes on the empty app. `make validate` checks `docs/examples/` against the import formats (placeholder that passes until task 5).
- Placeholder locked-dashboard screen served by Django (WhiteNoise) from the built PWA, with a Playwright screenshot at 1340×800.
- GitHub Actions `check.yml` runs `make check` on every PR and on `main` with a Postgres 18 service, and uploads screenshots and the Playwright report.
- `scripts/cloud-setup.sh` (Postgres 18 binaries from PGDG, Playwright Chromium pre-warm), tested in the session, then saved to the `arcadedashboard` environment through the environment tools (Jeff approves). `scripts/cloud-install.sh` installs uv and npm dependencies when lockfiles change.
- **Ask first:** none.
- **Done when:** a PR shows a green CI check with the screenshot artifact downloadable, and a fresh session on the environment runs `make check` green.

### 2. Deploy and previews *(parallel ok with 3 and 4)*
**Depends on:** 1. **Touches:** `.github/workflows/deploy.yml`, `.github/workflows/preview.yml`, `Dockerfile`, `docs/deploy.md`, `scripts/gcp-bootstrap.sh`, a config test.
- `scripts/gcp-bootstrap.sh`: one script Jeff runs once in Cloud Shell in ArcadeHub's project: enables APIs, creates `arcadedashboard-deploy` and `arcadedashboard-run` service accounts with least privilege, adds a WIF provider for this repo to the existing `github` pool, creates the Django secret key in Secret Manager, prints the GitHub variables to set. Idempotent. Mirrors ArcadeHub's `docs/deploy.md`.
- Deploy on merge to `main` after `make check`: build, push to Artifact Registry, run migrations as a Cloud Run Job, deploy the service to europe-west2.
- Previews: each PR gets a tagged Cloud Run revision and a Neon branch with synthetic seed data; both are deleted when the PR closes. The workflow comments the preview link on the PR.
- `docs/deploy.md`: every console step, the secrets Jeff enters, how to find a branch's preview link, rollback, and a cost table checked against current pricing.
- **Ask first:** Jeff has done the Neon items in `docs/before-you-start.md`? Do not create accounts.
- **Done when:** a PR shows a working preview link on the tablet, production serves `main`, and the monthly estimate in `docs/deploy.md` is within £20–30.

### 3. Experiment E1: Good Till API (read-only) *(parallel ok)*
**Depends on:** nothing. **Touches:** `docs/research/e1-goodtill.md`, `scripts/e1_goodtill_probe.py`.
- From the Good Till docs: login, sale fetch, listing recent sales and refunds, webhook registration and signing. Write a read-only probe script (GET only after login; refuses any other method) that Jeff runs in Cloud Shell with his credentials, printing field names and types only, never values.
- Answer: does a sale line carry the POS Pro `product_id`? the till and staff member? Do refunds fire a webhook, or can they be listed? Can sales since a time be listed for the reconciliation poll (spec R6a)? How are webhooks registered, and are they signed?
- **Ask first:** none (Jeff runs the script; no secrets in the session).
- **Done when:** `docs/research/e1-goodtill.md` answers each question with evidence, and a decisions entry records what the till tasks rely on.

### 4. Data model, service layer and business events — **Strong model**
**Depends on:** 1. **Touches:** `backend/` models, migrations, `backend/services/`, `backend/core/`, `docs/business-events-format.md` (additions only, with approval).
- Tables: staff, devices, settings, business events (insert-only by database role), and the order, line and line-part tables with the line state machine in `backend/core/` (spec §4.1, R2a, R5, R7, R15).
- Service layer: every action updates state and inserts one event in the same transaction; `client_action_id` idempotency; a test that fails if any action writes no event or any code writes these tables outside the service layer.
- Database roles: the app role can't UPDATE or DELETE events, capacity taps or refills (tested).
- Django admin for staff, devices and settings.
- **Ask first:** none.
- **Done when:** every spec rule for line states has a named unit test, the event and permission tests pass, and the admin site lists staff and settings.

### 5. Menu import *(parallel ok with 6)*
**Depends on:** 4. **Touches:** `backend/` menu app, `backend/services/menu_import.py`, admin import page, `docs/examples/menu-import/`.
- Stock items, menu items, components, choice groups, options, slots and till mappings, per `docs/menu-import-format.md` v1: validator (rules 1–11, each with a passing and failing fixture), dry run, import, deactivate-not-delete, idempotent re-import, `menu.imported` event.
- `make validate` runs the validator on `docs/examples/menu-import/`.
- **Ask first:** none.
- **Done when:** uploading the example files in the admin site shows a dry run, imports, and a second upload changes nothing.

### 6. Tablet shell and sign-in *(parallel ok with 5)*
**Depends on:** 4. **Touches:** `web/src/ui/` shell, `web/src/core/session.ts`, backend auth endpoints.
- Device registration by a Manager (R10b), admin username and password (R10a), PIN pad, 2-minute idle lock, roles (R8–R11), Manager re-PIN on manager actions.
- Locked dashboard layout with widget slots and alert queue (R19), side rail (§5), landscape 1340×800.
- **Ask first:** wording on the PIN pad and lock screen (Claude proposes).
- **Done when:** Playwright shows a locked dashboard, a PIN unlock, the idle lock after 2 minutes (with the injected clock), and a staff member blocked from a manager action, with screenshots.

### 7. PWA and kiosk on the tablets *(parallel ok with 8)*
**Depends on:** 2, 6. **Touches:** `web/` PWA config (`vite-plugin-pwa`), `docs/kiosk.md`.
- So the app can be tested in situ as early as possible (Jeff, 2026-12-26): an installable PWA (manifest, icons, service worker for the app shell only; data stays live), Screen Wake Lock, landscape lock, and it comes back to the locked dashboard after a restart or power cut.
- `docs/kiosk.md`: kiosk browser set-up on the Tab A9+, step by step, pointing at production (and how to point a tablet at a preview).
- **Ask first:** which kiosk browser (Fully Kiosk or FreeKiosk), checked against their current features and prices.
- **Done when:** Jeff has the locked dashboard running on a tablet at the venue, in kiosk mode, surviving a reboot, and the Playwright PWA checks pass.

### 8. Live updates and offline queue — **Strong model**
**Depends on:** 6. **Touches:** `backend/api/events.py`, `web/src/core/sync.ts`, `web/src/lib/storage.ts`.
- `GET /api/events?after=<id>` polled once a second; the tablet applies events to local state and survives reloads from its last cursor.
- Offline queue (R20): actions queue in IndexedDB with `client_action_id`, send in order when back online, and the "offline, N waiting" marker. Conflicts: first action wins; the loser is told (§7).
- **Ask first:** wording of the offline marker.
- **Done when:** a Playwright test shows an action on one tablet appearing on a second within 2 seconds, and actions taken offline arriving once, in order, after reconnecting.

### 9. Capacity and Quick tracker
**Depends on:** 5, 8. **Touches:** `web/src/ui/widgets/`, backend capacity and refill services.
- Capacity (R21–R24): +1/−1 big buttons with no PIN, count never below 0, warnings at 90% and 100% by colour and icon, 10-second undo. Graph of today's count.
- Quick tracker (R26–R27): popcorn refill, two slushie bowl buttons showing their current flavour, new bag, new cup; one tap each, 10-second undo; slushie flavour change with PIN (R26a); stock movements through recipes.
- **Ask first:** button labels and layout (Claude proposes with screenshots).
- **Done when:** taps work from the locked dashboard with no PIN, show on the other tablet within 2 seconds, and record events against the device; screenshots of both widgets at each warning level.

### 10. Calendar and day profiles *(parallel ok with 9)*
**Depends on:** 8. **Touches:** `backend/` calendar app, `web/src/ui/calendar/`, Capacity graph comparison line.
- Calendar import per `docs/calendar-import-format.md` v1 with day profiles; Claude generates the first CSV from ArcadeHub and gives it to Jeff (not committed).
- Day and week views, notes with versions, history and archive filter (R32–R36), Today widget.
- Capacity graph's comparison line from the last day of the same profile (R25).
- **Ask first:** none.
- **Done when:** notes can be added, edited (history shows both versions), archived and found with the filter; the graph shows a comparison line from synthetic data.

### 11. Till orders in — **Strong model**
**Depends on:** 3, 4, 5, 8. **Touches:** `backend/adapters/goodtill/`, `backend/services/orders.py`, the till check endpoint, the tablets' check timer in `web/src/core/`.
- Good Till adapter (read-only: no write calls exist), with a fake built from E1's field shapes (`docs/research/e1-goodtill.md`, Live results). Quick and full checks (R6a), triggered by registered tablets, one at a time on the server; idempotent on sale ID. No webhooks (agreed 2026-12-26).
- Orders and lines from sales (R1), per-station parts (R2a), auto-serve (R2, R3), unmapped-product alerts and back-fill on mapping (R4), voids and partial refunds from the till (R6).
- The "till orders aren't arriving" marker (R6c).
- **Ask first:** wording of the R6c marker (Claude proposes); a till line with no product, such as a promotion or miscellaneous item (recommended: keep it on the order, close it automatically, no alert); a line with a quantity above 1 (recommended: one order line per item, so each gets its own choices). Agreed 2026-12-26: quick check every 15 seconds, full check every 5 minutes.
- **Done when:** synthetic Good Till responses create the right orders, lines and events, late sales, refunds and voids are picked up, duplicates create nothing, two tablets don't double the checks, a failing Good Till shows the R6c marker, and unmapped products show as a Manager alert.

### 12. Details queue
**Depends on:** 8, 11. **Touches:** `web/src/ui/orders/`, backend details services.
- Order cards in arrival order (till, staff member, time, items, total); choice buttons per slot, buzzer number (R14), corrections until close-out (R15a); ageing colours (R17).
- **Ask first:** card layout and wording (Claude proposes with screenshots).
- **Done when:** a synthetic meal deal sale can be fully detailed in 2 taps per choice, the line leaves the queue, and screenshots show fresh, amber and red cards.

### 13. Station queues and kitchen chime
**Depends on:** 12. **Touches:** `web/src/ui/prep/`, backend prep services.
- Bar and kitchen queues by device role (R13); start cooking, ready, served; hold (no reason); substitution (R15); kitchen chime once per new order and the optional repeat (R16).
- **Ask first:** chime sound choice.
- **Done when:** a meal deal's kitchen and bar parts move independently and the line is served when both are; the chime plays in a test with the injected clock.

### 14. End of day
**Depends on:** 9, 13. **Touches:** `web/src/ui/end-of-day/`, backend close-out service.
- Still-open list, close-out with Shift Lead or Manager PIN, blocked while any line is open or held, Capacity drop (R18, R24), `day.closed` event; time-to-details and time-to-served per line on the dashboard.
- **Done when:** close-out is refused with an open line, succeeds once it's served, and resets Capacity to 0.

### 15. Go-live
**Depends on:** 7, 14. **Touches:** `docs/go-live.md`.
- `docs/go-live.md`: production checklist (menu import, calendar import, staff PINs, device registration, kiosk settings re-checked).
- **Done when:** Jeff has both tablets running the production app for a full test shift.

---

## M1 exit check

- For 2 weeks of normal trading, with no chasing from Jeff: refills are recorded steadily through each shift, Capacity is kept up to date, and every till transaction has all its details filled in (open lines at close: 0).
- Time from sale to details and to served, per line, is shown and reviewed.
- **Go/no-go for M2:** if details are still missed or staff need chasing after 2 weeks, fix the flow before M2 starts. Record the results and decision in `docs/decisions.md`.
