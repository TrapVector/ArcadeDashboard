# E1: Good Till API (read-only)

M1 task 3. Can the till order tasks rely on Good Till for sales, refunds and voids?

**Status:** answered from Good Till's documentation (read 2026-12-26). Rows marked *to confirm* wait for Jeff's run of `scripts/e1_goodtill_probe.py` against the live outlet. The published API reference was generated in March 2021, so the live shapes matter.

Sources:
- [API reference](https://apidoc.thegoodtill.com/) ("reference" below)
- [Webhooks](https://support.thegoodtill.com/support/webhook)
- [API overview](https://support.thegoodtill.com/support/api)
- [POS refunds](https://support.thegoodtill.com/how-to-refund-pos-sales)
- [Admins and users](https://support.thegoodtill.com/support/admins-and-users)

## Answers

| Question | Answer | Evidence | Live check |
|---|---|---|---|
| Does a sale line carry `product_id`? | Yes, as a UUID. It is null on lines that aren't a product, such as a promotion or a miscellaneous item. | Reference: `GET /sales/:id`, `GET /external/get_sales` | *To confirm*, and that it is the same ID as in the POS Pro export |
| The till? | Yes: `register_id`. `GET /registers` gives the names. | Reference: `GET /sales/:id`, `GET /registers` | *To confirm* |
| The staff member? | Yes: `staff_id`. The newer example of `GET /sales/:id` also has `staff_name` and `register_name`, but both are blank because it is a web order. | Reference: `GET /sales/:id` | *To confirm* the names are filled in for till sales |
| Do refunds fire a webhook? | Not documented. The sale events are `sale.completed`, `sale.transferred`, `sale.voided` and `sale.web_order_status_updated`. A refund may arrive as `sale.completed` for a new sale. | Webhooks page | Only a real refund with the webhook switched on can show this (task 11) |
| Can refunds be listed? | Probably, as sales of their own with negative quantities. That is how the reference says to record a refund through the API, and a sale also has a `refunds` list. | Reference: `POST /sale` (description only; never called), `GET /sales/:id` | *To confirm*, with the field that links a refund to its sale |
| Do voids fire a webhook, and can they be listed? | Yes to both: `sale.voided`, and `include_voided=1` when listing. | Webhooks page; reference: `GET /external/get_sales_details` | *To confirm* the listing |
| Can sales since a time be listed (R6a)? | Yes: `GET /external/get_sales_details` with `from`, `to` and `outlet_ids`, 50 sales a page. | Reference | *To confirm* |
| How are webhooks registered? | By hand in the POS Pro back office, signed in as the store owner: one page with the URL and a choice of events. The page describes a single URL for the store. There is no API for it in the reference. | Webhooks page | The page didn't load for Jeff (2026-12-26); see below |
| Are they signed? | No. Each request carries a fixed `Verification-Token` header to compare with the token shown in the back office. The body isn't signed. | Webhooks page | Not needed |

## What this means for the till tasks

**Webhooks**
- The message holds only the event name and the sale's ID. The server then fetches `GET /sales/<id>`. Because a message carries no data we act on, a forged one could only make us re-read a sale.
- Build the fetch URL from the ID, not from the `url` in the message, so the login token only ever goes to Good Till.
- Answer within 10 seconds. A failed message is retried about an hour later, so the poll is the real safety net.
- `message_id` stays the same across retries. The message's time is UTC; sale times are in the store's time zone.

**Delay**
- The tills send data to Good Till every 30 seconds, so an order can reach the tablet up to about 30 seconds after payment, plus our own handling. An offline till sends its sales when it reconnects.

**Poll (R6a)**
- `from` and `to` are times, but the reference has no "changed since" filter. A sale from an offline till, or a sale voided later, could be missed by asking only for the last few minutes. So the poll should re-read the whole trading day each time, with `include_voided=1`, and skip what it already has.
- A refund or void on a later day than its sale needs the original found by its link, not by date.
- The API overview says there is no rate limit today, and that this may change.

**Login**
- `POST /login` with subdomain, username and password returns a token. It lasts 12 hours and can be refreshed for two weeks with `GET /refresh_token`.
- Only admin or owner users can use the API, and Good Till advises a separate user for it. User permissions separate `read_sales` from `access_sales`, so a user with read permissions only may be possible, which would back up our read-only rule on Good Till's side. To check when that user is made.
- A login may see more than one outlet, so always ask for one outlet and check `outlet_id` on every sale.

**Privacy**
- Sales can include the customer's name, email and mobile and part of the card number. The adapter must keep only the fields it needs and never log a response.
- `GET /staffs` returns till passcodes. Don't call it; use the names on the sale.

## Proposal: sales arrive by polling, without webhooks

**Not agreed yet.** The spec and plan are unchanged until Jeff agrees.

On 2026-12-26 the webhook page didn't finish loading for Jeff's login. Good Till says the store owner sets the webhook up, for the whole store, so webhooks are treated as unavailable during development.

**How it would work**
- **Quick check, every 15 seconds:** ask for the sales of the last 15 minutes. One request, unless more than 50 sales fall in that window.
- **Full check, every 5 minutes:** re-read the trading day with voids included. This catches late uploads from an offline till, and later voids. After a gap, such as overnight, it starts from the last full check that worked.
- **What runs it:** the tablets. While a tablet is on, it asks our server every 15 seconds to check the till, locked or not. The server lets only one check run at a time, so two tablets don't double the requests. With no tablet on, nobody is waiting for an order, and the first tablet back triggers the catch-up.
- Both intervals are settings. If Good Till answers with errors, the server slows down, and tries again.

**Delay from payment to tablet**

| Step | Typical | Worst, when all is working |
|---|---|---|
| Till sends the sale to Good Till (every 30 seconds) | 15 s | 30 s |
| Wait for our next check (every 15 seconds) | 8 s | 15 s |
| Fetch, save, and show on the tablet | 2 s | 5 s |
| **Total** | **about 25 s** | **about 50 s** |

A webhook has the same first step, so it would save only the second row. These are estimates until measured live.

**Cost:** about 86,000 quick checks a month for 12-hour days. At about 1 second each, plus the full checks, that is roughly $2 to $3 a month of Cloud Run time, before the free allowance ([pricing](https://cloud.google.com/run/pricing), read 2026-12-26).

**Other ways to run it**
- Cloud Scheduler runs at most once a minute, so the typical delay would be about 50 seconds and the worst about 95.
- Cloud Scheduler starting a request that loops all day keeps a server running and billed the whole time, which is why live updates don't use SSE.

**Risks**
- Good Till has no rate limit today but says that may change. Four requests a minute, only while a tablet is on, is modest, and the interval can be raised.
- With no webhook, refunds depend entirely on being listable, so the live check of refunds matters more.
- If the checks stop working, no orders arrive and nothing else shows it. The tablets should say so.

**What would change**

| Where | Change |
|---|---|
| Spec R6 | Voids and refunds come from the poll, not from an event |
| Spec R6a | The poll becomes the way sales arrive: quick check every 15 seconds, full check every 5 minutes, both settings |
| Spec, new rule R6c | If the till hasn't been read for 2 minutes, the tablets show it (wording to agree in task 11) |
| Spec §7 and §8 | Remove "missed or late webhook" and "webhook requests are verified"; add the till being unreachable |
| Plan task 11 | Remove the webhook endpoint and the Cloud Scheduler job; add the two checks, the tablet trigger and R6c; the poll interval question is answered |
| Plan task 15 | Remove "Good Till webhook registered by Jeff" from the go-live checklist |
| `docs/before-you-start.md` | Remove the webhook signing secret |
| `docs/roadmap.md` | M1 till order flow: polling only |
| `CLAUDE.md` | Remove Cloud Scheduler from the hosting line, as nothing else in M1 uses it |

Webhooks could be added later as a speed-up without changing anything else, because processing is idempotent on the sale ID.

## Running the probe

The script needs only Python, sends nothing but GET requests after the login, saves nothing, and prints field names, types and yes/no answers.

1. Open [Google Cloud Shell](https://shell.cloud.google.com/).
2. Download and run it:

   ```
   curl -fsSLo e1.py https://raw.githubusercontent.com/TrapVector/ArcadeDashboard/m1/3-goodtill-api-check/scripts/e1_goodtill_probe.py
   python3 e1.py
   ```

3. Enter the store's subdomain, username and password when asked. The password stays hidden.
4. Copy the part between `BEGIN E1 REPORT` and `END E1 REPORT` back to the session.

It reads the last 7 days, then further back (up to 31) until it has seen a refund and a void.

To check that sale lines use the same product IDs as the POS Pro export, upload the export to Cloud Shell and add `--product-export products.csv`. If the ID column isn't called `product_id`, add `--export-column "<its name>"`. Delete the export from Cloud Shell afterwards.

## Live results

Waiting for the first run.
