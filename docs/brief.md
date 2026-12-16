# Project brief

Written with Claude from a design review on 15–16 Dec 2026. Milestone 0 moves this into `docs/spec.md` and the other docs, then deletes this file.

---

**Working title:** ArcadeDashboard (kept general, like ArcadeHub)

**Your name (as it should appear in the docs):** Jeff

**The idea, in a paragraph:**
An always-on tablet web app (PWA) for the staff at Continue Arcades Hemel. A top-level dashboard shows widgets and an alert queue at a glance; a side rail lists modules ("apps") that each have their own pages. At its core is an **order pipeline**: every till sale, party booking or manual order becomes an order whose lines move through filling in details, preparation, cooking and service. Along the way staff record what was actually handed over (which Fanta, which crisps with a meal deal), so every sale can be broken down by recipe into real stock usage. Everything staff do is written to one append-only event log, which is the audit trail and the data source for ArcadeHub.

**Who it's for:**
- Staff on shift: 3 on a busy Saturday afternoon, two tills (Good Till / SumUp POS Pro), one dashboard tablet downstairs behind the bar. Whoever rings the sale usually grabs it too; others help when they can.
- The kitchen runner: one person runs to the kitchen when needed. A kitchen tablet shows the kitchen queue so orders arrive without shouting.
- Shift leads and the manager: sign off open/close checklists, fix records, change settings.
- Jeff and ArcadeHub: stock accuracy and an operational event trail.

**Why it should exist:**
- The till's items are shared from the franchise and grouped (one "Fanta" for every flavour, a meal deal with no drink or crisp choice), and modifiers can't be added. About 40% more stock leaves than the till records, so stock numbers can't be trusted.
- Party food (Beyonk meal deal add-ons, Groupon, Day Out With The Kids) never hits the till and is co-ordinated by memory.
- Bar and kitchen co-ordinate by shouting.
- Refills (popcorn, slushie) aren't recorded anywhere.
- Temperature checks and closing checklists are on paper or a Google Form.
- SumUp's own KDS was considered: it runs off the same ambiguous till items and can't see bookings, so build, don't buy.

## Agreed design

**Architecture**
- **Orders are the core.** One order entity with lines, from any source (till, booking, manual). Modules operate on orders; they don't pass copies around.
- **Not everything is an order.** Three kinds of record: orders (with lines), tallies (people in/out, refills) and checks (temperatures, checklists).
- **Data model: current-state tables plus business events, written in one transaction** (decided 16 Dec 2026). Orders, lines, menu items, recipes, staff and settings are normal tables: they are the truth for screens and the Django admin site. Every action goes through one service layer that updates those tables *and* inserts a business event (e.g. `line.served` with actor, device and time) in the same database transaction, so the two can never disagree. No direct table writes outside the service layer; tests enforce that every action writes its event.
- **Insert-only where the record is the event.** Temperature checks, capacity taps and refills are facts when they happen: their tables are insert-only, enforced by Postgres permissions (no UPDATE or DELETE). A correction is a new row pointing at the one it replaces, so food-safety records can't be altered, even by a bug.
- **The events table drives** the audit trail, live updates to the tablets (Postgres LISTEN/NOTIFY → SSE) and the ArcadeHub feed (read by event ID cursor).
- **Considered and rejected:** full event sourcing (state rebuilt from events, e.g. the `eventsourcing` library): most complexity (projections, event versioning, rebuilds) and it fights Django's admin site; it can be added later for one area if ever needed, since the events are already stored. Plain row history (django-simple-history / pghistory) records field changes, not what happened. A time-series database isn't needed at this volume (TimescaleDB can be added to Postgres later). Volume is small: a few thousand events on a big day.
- **Modules, not micro-apps.** One codebase. Each module declares its pages, dashboard widget, alert types, permissions and event types.
- **State per line, not per order:** `needs details → ready to prep → served` (bar) or `→ cooking → ready → served` (kitchen), plus `held` (popcorn empty, fetching stock) and `voided`. The order's status is worked out from its lines. A buzzer is attached when any line can't be served at the counter.
- **Stations, not separate Bar and Kitchen apps.** One Prep module; each menu item has a station. The bar tablet shows the bar station and the details queue; the kitchen tablet shows the kitchen station.
- **Alerts are worked out from state.** An alert is a live view of "something needs a person" and clears itself when the condition clears, including when someone else deals with it on another device. No system notifications. Kitchen tablet chimes on a new order (in-app sound).
- **Separate from ArcadeHub.** This app is operational (write-heavy, real-time, up whenever the venue is open); ArcadeHub is analytics. This app exposes an events API with a cursor; ArcadeHub gets a new source module that reads it.
- **Own repo, own database.** Public repo like ArcadeHub: code and docs public, data never. No identifiable information in code, fixtures or docs; all of it lives in data.
- **Cloud hosted.** The venue runs on mobile internet (fairly reliable, no backup line). Tablets ride out short outages: writes queue locally and send when back; a manual "new order" button covers missing webhooks.

**Filling in details (the stock-critical flow)**
- Picking "Fanta Orange" records what was handed over. It's part of serving, 1–2 taps, and never blocks the next sale.
- Cards on the shared tablet show till, staff member who rang it (Good Till logs it), time, items and total, in arrival order.
- **No "leave until later" (Jeff, 16 Dec 2026).** Orders are first-class data, so the staff directive is: clear the queue, fill in every detail and mark every item served. There is no defer, skip or "unknown" option, and nothing is estimated; a deferral option would be the system falling over and being ignored.
- Backstops that keep the rule honest without a defer button: open lines age visibly on the dashboard (colour changes the longer they wait); at close, the Shift Lead sees any still-open orders and resolves them before signing off; a genuine mistake (wrong sale, refunded on the till) is voided with a reason, not left open. Time from sale to details/served is recorded per line, so slow spots show up in the data.

**Menu, recipes and stock**
- Each till product or booking add-on maps to a **menu item**: fixed components plus **choice slots** ("1 soft drink from group", "1 crisp from group"), station, prep lead time, holding limits. All editable as data, because new menu items are coming (burgers, BBQ chicken sub).
- Components are stock items using the **same IDs as the stock sheet** ("Continue Hemel – Stock System"). Serving a line, a refill or a discarded batch becomes stock movements.
- The stock sheet stays the master for counts and ordering. Counting stays on paper/photos (faster for staff). The two systems are unified later.

**People, sign-in and permissions**
- Like POS Pro: the tablet is locked, showing the dashboard read-only. Any interaction prompts for a PIN (the same PIN staff use on POS Pro, set by them at enrolment, stored hashed). Auto-lock after 2 minutes idle.
- **No PIN for capacity and refill taps (Jeff, 16 Dec 2026).** The Capacity +/- buttons and the Quick tracker refill buttons work straight from the locked dashboard, with no PIN prompt and no unlock. They must be the fastest interactions in the app; capacity faster still than refills. These taps are recorded against the device, not a person: who bumped the count at 2:32pm isn't worth the friction. A mis-tap is fixed by an undo on the widget (a few seconds) or the opposite tap, also with no PIN.
- Roles: **Staff** can do everything except the below. **Shift Lead** (and Manager) signs off open/close checklists. **Manager** edits past data and settings, and re-enters their PIN to confirm each manager action.
- Each module maps its capabilities to these roles. Every event records who did it.

## Modules

1. **Dashboard:** widgets plus the alert queue. Always on (kiosk browser, e.g. Fully Kiosk or FreeKiosk, plus the Screen Wake Lock API).
2. **Purchase details:** Good Till `sale.completed` webhook (fires immediately; payload has the sale ID and URL, so the server fetches the line items). Creates orders and the details cards.
3. **Booking orders:** Beyonk (booking-created webhook only, so edits and cancellations need reconciling from CSV exports or Beyonk's MCP), Groupon (manual entry form; just started), Day Out With The Kids (midnight summary email, read automatically from an inbound address). Bookings become scheduled orders released at a set time before the session; staff can pre-fill choices and adjust. Party food is the meal deal add-on (hot dog, crisps, soft drink), and Beyonk's "Premium Hot Dog, Soft Drink + Crisps" add-on (a Fab Frank), plus popcorn.
4. **Prep planner** (inside Booking orders): adds up scheduled lines and works back through each item's lead times to timed tasks ("6 buns out of the freezer by 11:00", "bain-marie on by 12:30"). Later adds a walk-in baseline from history.
5. **Prep (bar and kitchen stations):** queues, mark cooking/ready/served, hold with a reason, buzzer number. Unserveable lines end as a substitution or a refund (the refund itself is done on the till).
6. **Capacity:** tap up/down widget; graph over time. Limit **110** (machine seats, a setting), warnings at 90% and 100%. A **1-hour look-ahead**: people in now, minus expected departures (average dwell about 1.5 hours, a setting), plus booked guests arriving. Shows when the next walk-in group could be fitted in. Later fed by a door sensor (separate DIY people-counter project). Room to refine the model.
7. **Quick tracker:** popcorn refill (+ new bag?) and slushie refill (flavour, + new cup and straw?). One tap per refill, a second tap only for the extras. Refills are not on the till at all, so this is their only record.
8. **Temperatures and checklists:**
   - **Bain-marie batches.** Hot dogs are heated in the bain-marie directly for 45–60 minutes (no separate reheat step). Each batch records when it went in. House rule: probe at 75°C or above before serving and on the hourly checks. Legal floor for hot holding is 63°C. Below 63°C starts a 2-hour clock, ending in "reheat" or "discard". Discards are logged as waste (also stock movements).
   - **Fridges** at 8°C or below (legal maximum), aiming for 1–5°C. **Freezers** at -18°C or below. Checked at opening and closing at least; ranges per appliance; a failed check needs a corrective action before it can be saved.
   - **Open/close checklists** (later; the Google Form works for now). When they move in, a Shift Lead or Manager signs them off.
   - Rules to confirm against the venue's Safer Food, Better Business pack. Later: Wi-Fi temperature probes on fixed appliances.

## What a good first version does (milestone plan)

- **M1** (goal: deliver value and win staff buy-in): app shell, kiosk set-up, PIN sign-in and roles, Capacity (manual counter and graph), Quick tracker, the till order flow (Good Till webhook → details → bar/kitchen queues → served), menu items and recipes for the current menu, kitchen chime.
- **M2:** booking orders (Beyonk, Groupon, DOWTK), prep planner, capacity look-ahead using bookings.
- **M3:** bain-marie batches, temperature checks, events API for ArcadeHub.
- **Later:** open/close checklists (Google Form stays for now), door-sensor capacity, Wi-Fi temperature probes, phone access (parked until a killer feature appears; candidates: head-count validation, temperature checks on the go).

**Experiments to queue before or early in M1:**
- E1. Good Till: confirm API access and webhook registration for the Hemel outlet (token, Vendor-Id), and that the sale includes the staff member and till.
- E2. Beyonk: test the booking-created webhook (payload, signing) and the early-access Beyonk MCP for edits, cancellations and add-on details.
- E3. DOWTK: capture a summary email and decide the inbound route.

**What it definitely doesn't do (yet):**
- No phone version.
- No stock counting on the tablet; no replacement for the stock sheet.
- No system/push notifications.
- No payments or refunds (the till does that).
- No hardware integration for buzzers (staff enter the pager number).
- Not shared with other franchise sites.

**What success looks like:**
- Every line on every order is detailed and served by close (target 100%; open lines at close and time-to-clear shown on the dashboard).
- The gap between stock-count usage and recorded usage closes from about 40% towards waste and genuine shrinkage only.
- No missed or late party food; prep tasks start on time.
- Temperature checks done on time, with an auditable record.

**Constraints:**
- Hardware: Samsung Galaxy Tab A9+ tablets (one behind the bar, one in the kitchen; a camera-feed tablet is separate).
- Small monthly hosting cost is acceptable.
- Jeff writes Python professionally and has less TypeScript; the staff UI will be TypeScript regardless.
- **Stack decided (Jeff, 16 Dec 2026): Django + Postgres** backend (admin site for menu items, recipes and settings; groups and permissions for the three roles; mature, with plenty of examples for AI-assisted workflows), a React/TypeScript PWA for the tablets, live updates over SSE, hosted in the same Google Cloud project as ArcadeHub. Stage 5 confirms versions, the SSE approach, background jobs and hosting prices. Rejected: custom FastAPI (every manager screen by hand), PocketBase (pre-1.0, logic in Go/JS hooks), Supabase (Pro needed to avoid pausing; logic spread across SQL and functions), sync engines such as PowerSync, Electric and Zero (overkill for 2–3 tablets).

**Is any of this confidential?**
Business data (sales, staff, bookings, customers) is. The repo is public, so it holds code and docs only, with synthetic fixtures. Staff PINs are stored hashed.

**Links:**
- ArcadeHub repo (architecture rules to reuse: pure core, adapters with fakes, injectable clock): https://github.com/TrapVector/ArcadeHub
- Good Till webhooks: https://support.thegoodtill.com/support/webhook
- Good Till API docs: https://apidoc.thegoodtill.com

**Anything else:**
- Staff naming: "Max Ammo" on the till = Meal Deal; "Meal Deal Upgrade" swaps the Fab Frank for a Bad Boy; "Upgrade Max Ammo" swaps the soft drink for an alcoholic one. "Oasis tropical" = Oasis Citrus Punch. Hot dog buns arrive frozen and stay frozen until the day they're served; only vegan dogs are frozen.
- Design for a future in-house till: the order core should be usable as a till's backend, with Good Till as just one order source.
