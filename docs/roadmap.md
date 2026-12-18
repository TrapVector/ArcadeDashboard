# Roadmap

Milestones from M1 onwards. M0 (project setup) is done. Each milestone has a goal a user would understand, a scope, and an exit check. Only the current milestone is planned in detail (`docs/plan.md`); later ones are refined when they start.

## M1 — Till orders and trackers on the tablets

**Goal:** staff use the bar and kitchen tablets on every shift: till orders arrive by themselves, staff fill in what was handed over, the kitchen gets its orders without shouting, and capacity and refills are one tap each.

**Why first:** it tests the riskiest assumption, that staff will fill in every detail without it slowing service, and it delivers value straight away to win buy-in.

**In:**
- App shell, kiosk set-up on two Galaxy Tab A9+ tablets, PIN sign-in and roles, device registration.
- Live updates (polling) and the offline action queue.
- Capacity (+1/−1, warnings, graph with day-profile comparison) and Quick tracker (refills, slushie bowls and flavours).
- Menu, recipe and till-mapping import; calendar import.
- Till order flow: Good Till webhook and reconciliation poll → details queue → bar and kitchen stations → served; auto-serve, unmapped-product alerts, voids from the till, substitutions, buzzer numbers, ageing, kitchen chime.
- Calendar with day and week views and staff notes; Today widget.
- End-of-day close-out.
- Experiment E1 (Good Till API, read-only) before the till tasks.

**Out (and where it goes):**
- Booking orders, prep planner, capacity look-ahead → M2.
- Stock-take accuracy check → after M2 (needs party food recorded).
- Bain-marie batches, temperature checks, ArcadeHub events API → M3.
- Open/close checklists (Google Form stays), door sensor, Wi-Fi probes, phone access → later.

**Exit check:**
- For 2 weeks of normal trading, with no chasing from Jeff: refills are recorded steadily through each shift, Capacity is kept up to date, and every till transaction has all its details filled in (open lines at close: 0).
- Time from sale to details and to served, per line, is shown and reviewed.
- **Go/no-go for M2:** if details are still missed or staff need chasing after 2 weeks, fix the flow before M2 starts. Record the results and decision in `docs/decisions.md`.

## M2 — Party food and bookings

**Goal:** party food is on the tablets as scheduled orders, prep tasks start on time, and capacity looks an hour ahead.

**In:** experiments E2 (Beyonk webhook and MCP, read-only) and E3 (Day Out With The Kids summary email) first; Beyonk, Groupon and DOWTK booking orders on the calendar; prep planner; capacity look-ahead using bookings.

**Exit check:** no missed or late party food for 4 weeks; prep tasks started on time. Then the stock-accuracy check: tracked usage matches stock takes for 2 weeks (tolerance: spec O1).

## M3 — Food safety and ArcadeHub feed

**Goal:** bain-marie batches and fridge and freezer checks are recorded on time with records that can't be altered, and ArcadeHub reads the dashboard's events.

**In:** bain-marie batches and the 2-hour clock, waste logging, fridge and freezer checks with corrective actions (rules confirmed against the venue's Safer Food, Better Business pack); business events format frozen as v1; events API with cursor and an ArcadeHub source module.

**Exit check:** checks done at every due time for 4 weeks; ArcadeHub shows dashboard events daily.

## Deferred, not yet scheduled

- Open/close checklists: the Google Form works for now.
- Door-sensor capacity (separate DIY people-counter project).
- Wi-Fi temperature probes on fixed appliances.
- Phone access: parked until a killer feature appears (candidates: head-count validation, temperature checks on the go).
- Unifying the stock sheet with this app.
- An in-house till using the order core as its backend.
