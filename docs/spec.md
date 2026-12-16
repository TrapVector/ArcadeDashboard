# Spec

ArcadeDashboard (working title). Owner: Jeff. Status: draft in milestone 0; open questions in §10.

## 0. Confidentiality

The code and docs are public. Business data (sales, staff, bookings, customers, takings) is confidential and never goes in the repo: not in code, fixtures, docs, issues or pull requests. Fixtures are synthetic. Staff PINs are stored hashed.

## 1. Overview

An always-on tablet web app (PWA) for the staff at Continue Arcades Hemel. A top-level dashboard shows widgets and an alert queue at a glance; a side rail lists modules that each have their own pages.

At its core is an **order pipeline**: every till sale, party booking or manual order becomes an order whose lines move through filling in details, preparation, cooking and service. Along the way staff record what was actually handed over (which Fanta, which crisps with a meal deal), so every sale can be broken down by recipe into real stock usage. Every action staff take is also written as a business event, which is the audit trail and the data source for ArcadeHub.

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

<!-- FILL: the rules. Define terms first, then rules as short bullets, each specific enough to become a named test ("A task can't be completed while it has unfinished subtasks"). Subsections per area (4.1, 4.2 …). Link data definitions to contract docs rather than repeating them. -->

## 5. Interfaces

<!-- FILL: screens (for a UI), commands and flags (for a CLI), endpoints (for an API), or public functions (for a library). For each: what's on it, what it does, and how you get to it. Reference mockups or the design system if there are any. -->

## 6. Data and state

<!-- FILL: what is stored, where, for how long, and what happens if storage fails or the data is old or corrupt. Mark anything that identifies a person. -->

## 7. Errors and edge cases

<!-- FILL: bad input, no network, empty states, time zones and midnight, first run, very large or very small inputs. -->

## 8. Non-functional requirements

<!-- FILL: accessibility, performance, size, offline, security, privacy, supported platforms and versions. Defaults for anything with a UI: every interactive element keyboard-reachable, colour never the only signal, respects reduced motion. -->

## 9. Out of scope

<!-- FILL: what's deliberately not in the current milestone, and where it's planned (link roadmap milestones). -->

## 10. Open questions

Numbered for good (O1, O2, …); numbers are never reused. Strike a question through when it's resolved, with the date and where the answer went. Unresolved questions say which milestone they block.

- **O1. How close must tracked stock usage be to the stock take to count as a match?** Postponed by Jeff, 2026-12-16. Blocks: the stock-accuracy check after M2.

<!-- FILL: questions from spec review rounds, e.g.
- ~~**O1. What happens at midnight?**~~ Resolved YYYY-MM-DD: see §4.3.
- **O2. Do we keep history beyond 30 days?** Blocks: M2.
If there are none: "None open." -->
