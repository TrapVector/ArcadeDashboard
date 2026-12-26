# E1: Good Till API (read-only)

M1 task 3. Can the till order tasks rely on Good Till for sales, refunds and voids?

**Result: yes.** Sales, refunds and voids can all be read by polling, with the product, till and staff member on each sale. One check is left: that these product IDs match the POS Pro export.

Based on Good Till's documentation (read 2026-12-26) and Jeff's run of `scripts/e1_goodtill_probe.py` against the live outlet the same day. The published reference was generated in March 2021 and is out of date in places; where they differ, trust the live results.

Sources:
- [API reference](https://apidoc.thegoodtill.com/) ("reference" below)
- [Webhooks](https://support.thegoodtill.com/support/webhook)
- [API overview](https://support.thegoodtill.com/support/api)
- [POS refunds](https://support.thegoodtill.com/how-to-refund-pos-sales)
- [Admins and users](https://support.thegoodtill.com/support/admins-and-users)

## Answers

| Question | Answer | Evidence | Live check |
|---|---|---|---|
| Does a sale line carry `product_id`? | Yes, as a UUID. It is null on lines that aren't a product, such as a promotion or a miscellaneous item. | Reference: `GET /sales/:id`, `GET /external/get_sales` | Every line has the field; some are empty. Every ID sold is in Good Till's own product list. Not yet compared with the POS Pro export |
| The till? | Yes: `register_id`. `GET /registers` gives the names. | Reference: `GET /sales/:id`, `GET /registers` | Confirmed on every sale, with the name included |
| The staff member? | Yes: `staff_id`. The newer example of `GET /sales/:id` also has `staff_name` and `register_name`, but both are blank because it is a web order. | Reference: `GET /sales/:id` | Confirmed on every sale, with the name included |
| Do refunds fire a webhook? | Not documented. The sale events are `sale.completed`, `sale.transferred`, `sale.voided` and `sale.web_order_status_updated`. A refund may arrive as `sale.completed` for a new sale. | Webhooks page | Not tested; webhooks aren't used |
| Can refunds be listed? | Yes, as sales of their own with negative quantities. | Reference: `POST /sale` (description only; never called), `GET /sales/:id` | Confirmed, with a link to the original sale (below) |
| Do voids fire a webhook, and can they be listed? | Yes to both: `sale.voided`, and `include_voided=1` when listing. | Webhooks page; reference: `GET /external/get_sales_details` | Listing confirmed |
| Can sales since a time be listed (R6a)? | Yes: `GET /external/get_sales_details` with `from`, `to` and `outlet_ids`, 50 sales a page. | Reference | Confirmed, including paging. Oldest first |
| How are webhooks registered? | By hand in the POS Pro back office, signed in as the store owner: one page with the URL and a choice of events. The page describes a single URL for the store. There is no API for it in the reference. | Webhooks page | The page didn't load for Jeff (2026-12-26); see below |
| Are they signed? | No. Each request carries a fixed `Verification-Token` header to compare with the token shown in the back office. The body isn't signed. | Webhooks page | Not needed |

## What this means for the till tasks

**Webhooks** (not used for now; kept in case they are added later)
- The message holds only the event name and the sale's ID. The server then fetches `GET /sales/<id>`. Because a message carries no data we act on, a forged one could only make us re-read a sale.
- Build the fetch URL from the ID, not from the `url` in the message, so the login token only ever goes to Good Till.
- Answer within 10 seconds. A failed message is retried about an hour later.
- `message_id` stays the same across retries. The message's time is UTC; sale times are in the store's time zone.

**Delay**
- The tills send data to Good Till every 30 seconds, so an order can reach the tablet up to about 30 seconds after payment, plus our own handling. An offline till sends its sales when it reconnects.

**Poll (R6a)**
- `from` and `to` are times, but the reference has no "changed since" filter. A sale from an offline till, or a sale voided later, could be missed by asking only for the last few minutes. So the full check re-reads the whole trading day, with `include_voided=1`, and skips what it already has.
- A refund or void on a later day than its sale needs the original found by its link, not by date.
- The API overview says there is no rate limit today, and that this may change.

**Login**
- `POST /login` with subdomain, username and password returns a token. It lasts 12 hours and can be refreshed for two weeks with `GET /refresh_token`.
- Only admin or owner users can use the API, and Good Till advises a separate user for it. User permissions separate `read_sales` from `access_sales`, so a user with read permissions only may be possible, which would back up our read-only rule on Good Till's side. To check when that user is made.
- A login may see more than one outlet, so always ask for one outlet and check `outlet_id` on every sale.

**Privacy**
- Sales can include the customer's name, email and mobile and part of the card number. The adapter must keep only the fields it needs and never log a response.
- `GET /staffs` returns till passcodes. Don't call it; the names are on the sale.

## Sales arrive by polling, without webhooks

Agreed by Jeff on 2026-12-26. The rules are in the spec (R6, R6a, R6c) and plan task 11; this section holds the reasoning.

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
- If the checks stop working, no orders arrive and nothing else shows it. The tablets should say so.

Webhooks could be added later as a speed-up without changing anything else, because processing is idempotent on the sale ID.

## Open tickets, before payment

**Question (Jeff, 2026-12-26):** can we read a ticket while it is still being rung up, so orders reach the tablet before payment and feel like part of the work?

**Answer so far:** nothing documented lets us. The tills do share some unpaid tickets with Good Till, so a live check is worth doing before ruling it out.

What Good Till's pages say:
- The [API reference](https://apidoc.thegoodtill.com/) lists only completed sales, plus voided ones if asked. It has no filter for open, saved or parked sales, and no way to find their IDs. `GET /external_sale/sales` does list outstanding orders, but only those created outside the till, such as web orders.
- No [webhook event](https://support.thegoodtill.com/support/webhook) covers a ticket being opened, saved or changed.
- The [back office sales page](https://support.thegoodtill.com/support/sales) does show "taken" (opened, not completed) and "parked" (saved) sales. So Good Till holds some of them.
- [Tables sync to the other tills](https://support.thegoodtill.com/syncing-guidelines) within about 30 seconds, and staff are told to [save a sale](https://support.thegoodtill.com/what-are-flagged-sales) before opening it on another till.

| | Leaves the till by itself? |
|---|---|
| A completed sale | Yes |
| A saved sale or a table | Probably, once staff press save |
| Items on a ticket nobody has saved | Not documented. The live check shows it |

If open tickets only appear once saved, staff would have to save every order before taking payment. That is an extra step on every sale, which works against the aim.

Completed sales may also arrive faster than the 30 seconds Good Till quotes. In the reference's example of an ordinary till sale, Good Till stored the line about 1 second after the receipt number was made. If that is normal here, most of our delay is our own 15-second check, which we can shorten.

### Live check

Two read-only runs, with the script fetched as in "Running the probe":
- `python3 e1.py --timing`, at any time. From the last week's sales: how long a ticket is open before payment, and how soon Good Till has it. Reading tickets early can't save more time than tickets stay open.
- `python3 e1.py --live 10`, while the till is in use. Looks every 5 seconds for unpaid tickets, and times how soon paid ones appear. During it: ring up one item and leave it for a minute; save the ticket and wait a minute; add an item, save, and wait a minute; then void it.

The last three questions it asks use filters Good Till doesn't document. An unknown filter on a GET request changes nothing, but it may simply be ignored.

### Ways to make the tablets useful sooner

**Proposal, not agreed.** The spec and plan are unchanged.

1. **Start kitchen orders on the tablet (recommended).** Staff tap the meal deal and its choices while the customer is still ordering. The kitchen sees it at once, with no shouting. When the till sale arrives, the server matches it to the order by product and time, and nothing is left to fill in. The choices are entered once, as now; the extra is one tap for the item. A till sale with no match still appears for its details, so nothing is lost. An order with no sale after a few minutes is flagged. This changes spec R6b ("only the till creates orders") and R1, and needs its own rules for matching.
2. **Check Good Till every 5 seconds instead of 15.** Saves about 5 seconds on average, for roughly $7 a month of Cloud Run time in place of $2 to $3, before free allowances. Worth doing if the live check shows sales arrive quickly.
3. **Read open tickets**, if the live check finds them without staff having to save. Undocumented, so it could stop working without notice.

Options 1 and 2 work together. The delay matters much less with option 1, because the kitchen no longer waits for the till.

## Running the probe

The script needs only Python, sends nothing but GET requests after the login, saves nothing, and prints field names, types and yes/no answers.

1. Open [Google Cloud Shell](https://shell.cloud.google.com/).
2. Download and run it:

   ```
   curl -fsSLo e1.py https://raw.githubusercontent.com/TrapVector/ArcadeDashboard/main/scripts/e1_goodtill_probe.py
   python3 e1.py
   ```

3. Enter the store's subdomain, username and password when asked. The password stays hidden.
4. Copy the part between `BEGIN E1 REPORT` and `END E1 REPORT` back to the session.

It reads the last 7 days, then further back (up to 31) until it has seen a refund and a void.

To check that sale lines use the same product IDs as the POS Pro export, upload the export to Cloud Shell and add `--product-export products.csv`. If the ID column isn't called `product_id`, add `--export-column "<its name>"`. Delete the export from Cloud Shell afterwards.

## Live results

From the run on 2026-12-26. "Some" and "all" describe the days the script read, not a guarantee.

**One request is enough.** `GET /external/get_sales_details` returns whole sales with their lines, till and staff names. There is no need to fetch each sale, or the till list.

Fields the adapter needs from it:

| Field | Type | Use |
|---|---|---|
| `id` | UUID text | Sale ID, for idempotency |
| `outlet_id` | UUID text | Check it is our outlet |
| `order_status` | text (`COMPLETED`, `VOIDED`) | Voids |
| `sales_date_time` | date and time text | Sale time, in the store's time zone |
| `order_no`, `receipt_no` | whole number, number as text | Matching a card to a receipt |
| `register.id`, `register.register_name` | UUID text, text | Till |
| `staff.id`, `staff.staff_name` | UUID text, text | Staff member |
| `sales_details.total` | number as text | Total |
| `sales_details.metadata` | JSON stored as text | `is_refund_sale`, `original_sale_id` |
| `sales_details.sales_items[].id` | UUID text | Line ID |
| `sales_details.sales_items[].product_id` | UUID text or null | Product |
| `sales_details.sales_items[].product_name` | text | Name for unmapped products |
| `sales_details.sales_items[].quantity` | whole number | Can be above 1; negative on refunds |
| `sales_details.sales_items[].item_type`, `is_removed` | text, whole number | Meanings to check in task 11 |

Everything else is dropped before saving, card details above all: the same response holds the last digits of the card, the authorisation code and the payment reference.

**Refunds**
- A refund is a new sale with status `COMPLETED`, so status alone doesn't show it. Look for `is_refund_sale` in the metadata, or negative quantities.
- `original_sale_id` in the metadata holds the original sale's ID, so a refund on a later day still finds its order.
- The link names the sale, not the line. Match lines by `product_id`.
- Some refund lines have no `product_id`. Good Till's help page says that refunding without ticking the items records a miscellaneous item. Those need the "staff pick the line" alert (R6).
- The original sale doesn't change: its status and its `refunds` list stay as they were. Re-reading it would never show the refund.

**Voids**
- Voided sales have status `VOIDED`, still have their lines, and some have no payments. They may be baskets cleared before anyone paid. A void of a sale we never saw must not create an order.

**Lines without a product**
- Some ordinary lines have no `product_id`. The reference shows this for promotions and miscellaneous items. They can't be mapped, so R4 doesn't fit them (question in task 11).

**Paging**
- Sales come oldest first, 50 at most a page. When a page is full, read on: the newest sales are on the last page.
- Good Till mixes number types: the same amount can be text, a decimal or a whole number.

**Still open**
- The report combines the list and single-sale answers for refunds, so it doesn't prove the refund fields are in the list itself. If they aren't, the adapter fetches that one refund with `GET /sales/<id>`. Check in task 11.
- Does `product_id` match the `product_id` in the POS Pro export? The script can check with `--product-export`. The menu import depends on it.
- The real delay from payment to tablet, measured in task 11.
