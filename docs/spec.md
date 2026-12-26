# Spec

ArcadeDashboard (working title). Owner: Jeff. Status: agreed for M1 on 2026-12-17 (milestone 0); open questions in §10.

## 0. Confidentiality

The code and docs are public. Business data (sales, staff, bookings, customers, takings) is confidential and never goes in the repo: not in code, fixtures, docs, issues or pull requests. Fixtures are synthetic. Staff PINs are stored hashed.
- R10a. Managers sign in to the admin site with a separate username and password, not the PIN.
- R10b. A Manager registers each tablet once, as "bar" or "kitchen". The tablet keeps a long-lived device credential that a Manager can revoke.

## 1. Overview

An always-on tablet web app (PWA) for the staff at Continue Arcades Hemel. A top-level dashboard shows widgets and an alert queue at a glance; a side rail lists modules that each have their own pages.

At its core is an **order pipeline**: every till sale or party booking becomes an order whose lines move through filling in details, preparation, cooking and service. Along the way staff record what was actually handed over (which Fanta, which crisps with a meal deal), so every sale can be broken down by recipe into real stock usage. Every action staff take is also written as a business event, which is the audit trail and the data source for ArcadeHub.

Why build rather than buy: the till's items are shared from the franchise and grouped (one "Fanta" for every flavour, a meal deal with no drink or crisp choice) and can't take modifiers, so about 40% more stock leaves than the till records. Party food (Beyonk add-ons, Groupon, Day Out With The Kids) never reaches the till and is co-ordinated by memory. Bar and kitchen co-ordinate by shouting. Refills aren't recorded anywhere. Temperature checks and closing checklists are on paper or a Google Form. SumUp's own KDS runs off the same ambiguous till items and can't see bookings.

A good experience, in Jeff's words: orders are clear, kitchen prep is smooth and nothing gets in the staff's way. The tablet doesn't feel like extra work.

## 2. Users

- **Staff on shift:** up to 3 on a busy Saturday afternoon, two tills (Good Till / SumUp POS Pro), one dashboard tablet downstairs behind the bar. Whoever rings the sale usually grabs it too; others help when they can.
- **The kitchen runner:** one person runs to the kitchen when needed. A kitchen tablet shows the kitchen queue so orders arrive without shouting.
- **Shift Leads and the Manager:** sign off checklists, fix records, change settings.
- **Jeff and ArcadeHub:** stock accuracy and an operational event trail.

Devices: Samsung Galaxy Tab A9+ tablets, one behind the bar and one in the kitchen, in a kiosk browser, on whenever the venue is open. The venue runs on mobile internet (fairly reliable, no backup line).

Not for: customers, other franchise sites, or use on phones (parked until a feature needs it).

## 3. Goals and success

M1 goal: deliver value and win staff buy-in.

| Goal | Measure |
| :- | :- |
| Every line on every order is detailed and served by close | Open lines at close (target 0, i.e. 100% cleared) and time from sale to details and to served, per line, shown on the dashboard |
| Recorded stock usage matches what leaves the stockroom | Gap between stock-count usage and recorded usage closes from about 40% towards waste and genuine shrinkage only |
| No missed or late party food (M2) | Prep tasks started on time; no party order served late |
| Temperature checks on time with an auditable record (M3) | Checks done at each due time; records can't be altered |
| M1: staff buy-in | For 2 weeks of normal trading, with no chasing: refills are recorded steadily through each shift (more than sporadic data), Capacity is kept up to date, and every till transaction has all its details filled in |
| After M2: stock accuracy | Tracked stock usage matches the stock takes for 2 weeks, once party orders are recorded (tolerance: O1) |

Optimising for: getting it on the bar tablet fast and learning from real shifts, rather than polish. No fixed date; as soon as possible.

Constraints: hosting up to £20–30 a month, shared with Jeff's other projects (ArcadeHub) where that pools resources; Jeff writes Python professionally and less TypeScript; the tablets above.

Non-goals (see §9): no phone version, no stock counting on the tablet or replacement for the stock sheet, no system or push notifications, no payments or refunds (the till does that), no buzzer hardware integration, not shared with other franchise sites.

## 4. Core behaviour

Principle (Jeff, 2026-12-16): **as automatic as possible.** If staff don't need to intervene, they aren't interrupted.

### 4.1 Terms

- **Order:** one till sale or (M2) booking, with one or more **lines**. Sources: till (Good Till); booking from M2. A future in-house till would be another source.
- **Line:** one item on an order. Its state moves `needs details → ready to prep → served` (bar) or `→ cooking → ready → served` (kitchen), plus `held` (temporary), or ends `substituted` or `voided` (from the till only). The order's status is worked out from its lines.
- **Menu item:** what a till product or booking add-on maps to: fixed components, **choice slots** ("1 soft drink from group"), a station (or none), prep lead time, holding limits.
- **Station:** where a line is prepared: bar or kitchen. Items with no station need no preparation.
- **Mapping:** the link from a till product to a menu item. Every till product must have one; products that aren't food or drink (such as game credit) map to "not tracked".

### 4.2 Till orders

- R1. A Good Till sale creates one order, with one line per item sold, recorded against the till and the staff member who rang it.
- R2a. A line whose menu item has components at more than one station (a meal deal: hot dog in the kitchen, drink and crisps at the bar) splits into one part per station. Each part moves through its own states; the line is served when every part is.
- R2. A line whose menu item has no station and no choice slots is marked served automatically when the sale arrives, and never appears on a tablet.
- R3. A line mapped to "not tracked" is recorded on the order and closed automatically; it creates no stock movement.
- R4. A line whose till product has no mapping is an error: it is logged as an alert for a Manager to map later, and never blocks staff or appears in their queues. When the Manager maps it, the line is processed under the new mapping. Its past lines are back-filled, creating their stock movements.
- R5. Only lines that need a choice filled in, or preparation at a station, appear on a tablet.
- R6. Voids come only from the till, so the till stays the one source of truth: there is no void button on the tablet. When a sale is refunded or voided on the till, its lines are voided automatically, when the server's checks of Good Till find it (R6a). A partial refund voids the lines for the refunded products; if it's unclear which line, an alert asks staff to pick.
- R6a. Sales, refunds and voids arrive by polling Good Till; there are no webhooks. A quick check every 15 seconds reads the last 15 minutes of sales. A full check every 5 minutes re-reads the trading day, voids included, and goes back to the last full check that worked if there was a gap. Both intervals are settings. The tablets trigger the checks while they are on, locked or not, and the server runs one check at a time. Processing is idempotent on sale ID. An order should reach the tablet about 25 seconds after payment, and within about 50.
- R6b. In M1 only the till creates orders; there are no manual orders (staff food is rung on the till with a discount). Bookings become a second order source in M2.
- R6c. If Good Till hasn't been read successfully for 2 minutes, the tablets show that till orders aren't arriving.
- R7. There is no defer, skip or "unknown" option for a line. A genuine mistake is refunded or voided on the till (R6).

### 4.3 Sign-in and roles

- R8. The tablet is locked by default and shows the dashboard read-only. Any action other than R9's prompts for a PIN. It locks again after 2 minutes idle.
- R9. Capacity +/- and Quick tracker refill taps work from the locked dashboard with no PIN, and are recorded against the device. A mis-tap is undone from the widget within 10 seconds, or by the opposite tap, also with no PIN.
- R10. PINs are the same as on POS Pro. A Manager sets each staff member's PIN (POS Pro PINs are manager-managed). PINs are stored hashed.
- R11. Roles: **Staff** can do everything except the below. **Shift Lead** (and Manager) signs off open/close checklists. **Manager** edits past data and settings, and re-enters their PIN to confirm each manager action.
- R12. Every action writes a business event (`docs/business-events-format.md`) recording who did it (or which device, for R9 taps), in the same transaction as the change.

### 4.4 Prep, kitchen and end of day

- R13. Each station's tablet shows its queue in arrival order: the bar tablet shows the bar station and the details queue; the kitchen tablet shows the kitchen station.
- R14. A line that can't be served at the counter gets a buzzer (pager) number, entered by whoever fills in its details, in the same 1–2 taps.
- R15. Hold is temporary and needs no reason. An unserveable line ends as a substitution or a refund on the till. For a substitution, staff pick the menu item actually handed over: the original line is marked substituted and a new line is added, so stock is recorded for what left.
- R15a. Staff can change a filled-in choice (for example the wrong Fanta tapped) until the day is closed out; after that only a Manager can. Each change is an event.
- R16. The kitchen tablet chimes (in-app sound) once for each new kitchen order. A repeat chime, while nobody has started the order, can be turned on or off, and its delay is a setting (default: on, 2 minutes).
- R17. Open lines age visibly: amber at 5 minutes and red at 10 by default, both settings. Time from sale to details, and from sale to served, is recorded per line.
- R18. In M1 an end-of-day "still open" view lists every open line. The Shift Lead closes out the day (which also resets Capacity, R24), and closing needs a Shift Lead or Manager PIN and is blocked until every line is served, substituted or voided from the till (held lines block it too). There is no checklist sign-off until checklists move in.

### 4.5 Alerts

- R19. An alert is a live view of "something needs a person" and clears itself when the condition clears, including when someone deals with it on another device. No system or push notifications.

### 4.6 Short outages

- R20. Taps, details and prep actions keep working through a short internet outage: they queue on the tablet and are sent, in order, when the connection returns. Till sales arrive late in that case, because they come from Good Till.

### 4.7 Capacity

- R21. The Capacity widget has two big buttons, +1 and −1, easy to hit without looking while watching the door. Nothing else on it needs a tap. Fast, easy, simple.
- R22. The count never goes below 0.
- R23. Limit 110 (machine seats, a setting), with warnings at 90% and 100%. A warning changes the widget's colour and icon; no sound.
- R24. The count is not reset automatically. The Shift Lead closes out the day, which drops any left-over count to 0 and keeps the day's history.
- R25. A graph shows today's count over time, with a faint comparison line: the most recent past day of the same day profile as ArcadeHub uses (term-time weekday, or weekend / school-holiday weekday; source O4). The 1-hour look-ahead (expected departures and booked arrivals) comes in M2.

### 4.8 Quick tracker

- R26. Every refill is its own top-level button, one tap each, with no follow-up prompt: popcorn refill, a slushie refill button for each of the machine's two bowls, new popcorn bag, new slushie cup. They are separate events, not one combined event.
- R26a. Each slushie bowl has a current flavour, chosen from a configurable list of flavours, each tied to its stock item (syrup). The bowl's button shows the flavour, and its refill records that flavour's stock item. Staff change a bowl's flavour on the widget (PIN needed); the change is an event, so every refill is attributed to the flavour in the bowl at the time.
- R27. Refills aren't on the till, so these taps are their only record. Each tap becomes stock movements through the item's recipe.

### 4.9 Menu, recipes and stock items

- R28. The stock sheet (the stock system spreadsheet) stays the master for stock items, counts and ordering. Stock items use the stock sheet's IDs.
- R29. Menu items, recipes, choice groups, stock items and till mappings are loaded from files in one documented import format (contract: `docs/menu-import-format.md`), which Jeff exports and imports himself. Imports are repeatable: re-running the same file changes nothing, and a changed file updates what changed. Real menu data never goes in the repo.
- R30. A Manager can also edit menu items and settings in the admin site.

### 4.10 Calendar

The calendar is first-class, like orders (Jeff, 2026-12-17): days are things the app knows about, and other modules hang off them.

- R31. Each date has a day profile: term-time weekday, or weekend / school-holiday weekday, as ArcadeHub defines it, from Hertfordshire school periods and bank holidays. To start, these load from a calendar CSV in the format in `docs/calendar-import-format.md`, which Claude generates from ArcadeHub; a sync from ArcadeHub comes later. A missing date has an "unknown" profile, and nothing else breaks.
- R32. A calendar module has day and week views. Each day shows its profile, bank holiday name if any, and staff notes.
- R33. Any signed-in staff member can add a note to any day. A note holds text and, optionally, a time. No categories or reminders.
- R34. Notes aren't owned once posted: anyone signed in can edit any note. An edit creates a new version; only the latest is displayed, and anyone can view a note's history.
- R35. A note that's no longer needed is archived: hidden from the default views, shown with a filter, and never deleted.
- R36. The dashboard has a "Today" widget showing today's notes. The calendar marks days with notes coming up.
- R37. Later milestones add to the same calendar: bookings and prep tasks (M2), checks due (M3).

## 5. Interfaces

Landscape only, on an 11-inch tablet (Samsung Galaxy Tab A9+), touch only. Two tablets: bar and kitchen, each set in the admin site to a device role.

- **Locked dashboard** (home on both tablets): widgets and the alert queue, read-only except Capacity and Quick tracker taps (R9). Any other tap asks for a PIN.
- **PIN pad:** full-screen number pad; unlocks for the signed-in staff member until 2 minutes idle (R8).
- **Side rail:** lists modules: Dashboard, Orders (details queue), Prep (station queue), Calendar, and Manager pages for Managers.
- **Dashboard widgets (M1):** Capacity (R21–R25), Quick tracker (R26), open orders summary with ageing colours (R17), Today's notes (R36), alerts (R19).
- **Details queue** (bar tablet): order cards in arrival order, showing till, staff member, time, items and total. Tapping a line with a choice slot shows the group's options as big buttons; one tap per choice, plus buzzer number where needed (R14).
- **Station queue** (bar and kitchen): lines to prepare, with actions start cooking, ready, served, hold, substitute.
- **End of day:** the still-open list and the close-out button (R18, R24).
- **Calendar:** day and week views, notes, archive filter, note history (R32–R35).
- **Admin site** (Django admin, Manager only, on any browser): staff and PINs, devices, menu items, choice groups, stock items, till mappings, settings, unmapped-product alerts, imports.

Wording: Claude proposes on-screen text using the staff's own names for products, which live in the menu data, not the code; Jeff approves visible wording in each task's PR.

## 6. Data and state

- Live updates: each tablet asks the server once a second for business events after the last one it has (by event ID), and applies them. No open connections; after an outage it simply catches up from its last event.
- Postgres (Neon) holds all data: current-state tables plus a business-events table, written in one transaction through the service layer. Capacity taps, refills and (M3) temperature checks are insert-only, enforced by database permissions; a correction is a new row pointing at the one it replaces.
- Kept indefinitely: orders, lines, business events, capacity and refill records. Volume is a few thousand events on a big day.
- Nothing is deleted: this is audit data. Staff who leave are deactivated, not deleted, so history still shows who did what. Staff records hold only a display name, role and hashed PIN.
- Identifying data: staff display names, and the till staff member recorded on each sale. Customer details are not stored in M1.
- Real data never goes in the repo; fixtures are synthetic.

## 7. Errors and edge cases

- Internet outage: R20. The tablet shows a clear "offline, N actions waiting" marker.
- Good Till can't be reached: the tablets say so (R6c), the server keeps trying at a slower rate, and the next full check catches up (R6a).
- A sale that reaches Good Till late, such as from an offline till: the full check picks it up (R6a).
- Unmapped till product: R4.
- Two tablets acting on the same line: the first action wins; the second sees the line's new state and is told it was already done.
- Days run on venue local time (Europe/London), including across clock changes; a "day" is the trading day closed out by the Shift Lead.
- Empty states: an empty queue says so plainly ("All clear").

## 8. Non-functional requirements

- Fast: a Capacity or refill tap shows on screen immediately (optimistic), and on the other tablet within 2 seconds (polling once a second, §6).
- Always on while the venue is open; the tablet survives a reload or restart and comes back to the locked dashboard.
- Accessibility: large touch targets (at least 48px, bigger for Capacity), colour never the only signal (ageing and warnings also use icons or text), respects reduced motion.
- Security: PINs hashed; manager actions re-confirmed by PIN; the tablets' device identity is a credential set up by a Manager; only a registered tablet can trigger a till check.
- Privacy: no customer data in M1; staff data limited to display name, role and hashed PIN.
- Cost: hosting within £20–30 a month.

## 9. Out of scope

- No phone version (parked: later).
- No stock counting on the tablet; the stock sheet stays master.
- No system or push notifications.
- No payments or refunds; the till does that.
- No buzzer hardware integration.
- Not shared with other franchise sites.
- Booking orders, prep planner, capacity look-ahead: M2. Bain-marie batches, temperature checks, events API for ArcadeHub: M3. Open/close checklists, door sensor, Wi-Fi probes: later.

## 9a. Later milestones: design carried from the brief

Agreed in the design review of 15–16 Dec 2026; refined when each milestone is planned.

- **Booking orders (M2).** Beyonk (booking-created webhook only, so edits and cancellations are reconciled from CSV exports or Beyonk's MCP, read-only), Groupon (manual entry form) and Day Out With The Kids (midnight summary email, read from an inbound address) become scheduled orders, released a set time before the session; staff can pre-fill choices and adjust. Party food is the meal deal add-on (hot dog, crisps, soft drink), a premium hot dog add-on, and popcorn. Bookings show on the calendar.
- **Prep planner (M2).** Adds up scheduled lines and works back through each item's lead times to timed tasks ("6 buns out of the freezer by 11:00", "bain-marie on by 12:30"). Hot dog buns arrive frozen and stay frozen until the day they're served. Later adds a walk-in baseline from history.
- **Capacity look-ahead (M2).** People in now, minus expected departures (average dwell about 1.5 hours, a setting), plus booked guests arriving, over the next hour; shows when the next walk-in group could fit. Later fed by a door sensor.
- **Bain-marie batches (M3).** Hot dogs heat in the bain-marie for 45–60 minutes; each batch records when it went in. House rule: probe at 75°C or above before serving and on hourly checks. Legal floor for hot holding is 63°C; below it a 2-hour clock starts, ending in "reheat" or "discard". Discards are logged as waste (stock movements).
- **Fridges and freezers (M3).** Fridges at 8°C or below (legal maximum), aiming for 1–5°C; freezers at −18°C or below. Checked at opening and closing at least; ranges per appliance; a failed check needs a corrective action before it saves. Rules to confirm against the venue's Safer Food, Better Business pack.
- **Events API (M3).** ArcadeHub reads business events by ID cursor through a new source module.
- **Design for an in-house till.** The order core should work as a till's backend, with Good Till as one order source.
- **Architecture from ArcadeHub** (https://github.com/TrapVector/ArcadeHub): pure core, adapters with fakes, injectable clock.

## 10. Open questions

Numbered for good (O1, O2, …); numbers are never reused. Strike a question through when it's resolved, with the date and where the answer went. Unresolved questions say which milestone they block.

- **O1. How close must tracked stock usage be to the stock take to count as a match?** Postponed by Jeff, 2026-12-16. Blocks: the stock-accuracy check after M2.
- O2: number not used.
- ~~**O3. When an unmapped till product is mapped later, are its past lines back-filled?**~~ Resolved 2026-12-16: yes, back-filled (R4).
- ~~**O4. Where does the dashboard get school periods for the day profile (R25)?**~~ Resolved 2026-12-17: a calendar CSV import, generated by Claude from ArcadeHub, to start; a sync from ArcadeHub later, with no hard dependency (R31).
- ~~**O5. Calendar notes: M1 scope, who can edit, and how notes are removed.**~~ Resolved 2026-12-17: R33 to R36.
- ~~**O6. Meal deals span stations.**~~ Resolved 2026-12-17: R2a.
- ~~**O7. Partial refunds.**~~ Resolved 2026-12-17: R6.
- ~~**O8. Manager sign-in to the admin site.**~~ Resolved 2026-12-17: R10a.
- ~~**O9. Tablet set-up.**~~ Resolved 2026-12-17: R10b.
- ~~**O10. Undo window and who closes the day.**~~ Resolved 2026-12-17: R9, R18.
- ~~**O11. Hold and void reasons.**~~ Resolved 2026-12-17: hold needs no reason; voids only from the till (R6, R15).
- ~~**O12. Fixing a wrong detail.**~~ Resolved 2026-12-17: R15a.
- ~~**O13. Manual orders.**~~ Resolved 2026-12-17: no manual orders; the server polls the till instead (R6a, R6b).
- ~~**O14. Substitutions.**~~ Resolved 2026-12-17: R15.

