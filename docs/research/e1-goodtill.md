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
| How are webhooks registered? | By hand in the POS Pro back office, signed in as the store owner: one page with the URL and a choice of events. The page describes a single URL for the store. There is no API for it in the reference. | Webhooks page | Jeff to look at the page |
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
