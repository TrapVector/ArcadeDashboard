#!/usr/bin/env python3
"""Experiment E1: look at the shape of Good Till's API, without changing anything.

Jeff runs this in Cloud Shell with his own login. It needs only Python's standard library:

    python3 scripts/e1_goodtill_probe.py
    python3 scripts/e1_goodtill_probe.py --product-export ~/products.csv
    python3 scripts/e1_goodtill_probe.py --timing
    python3 scripts/e1_goodtill_probe.py --live 10

--timing measures, from past sales, how long tickets are open and how soon Good Till has them.
--live also watches for that many minutes while the till is in use, to see whether unpaid
tickets can be read and how soon a paid one appears.

Read-only: apart from the login itself, it can only send GET requests, and only to the paths
in ALLOWED. Anything else raises an error before it leaves the machine.

Private: the report holds field names, types, yes/no answers and typical delays in seconds. It
never prints a value from Good Till (no names, prices, counts, IDs or dates), and it saves nothing
to disk. The staff list is never requested, because Good Till includes till passcodes in it.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import getpass
import http.client
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Iterable, Iterator
from typing import Any
from zoneinfo import ZoneInfo

BASE_URL = "https://api.thegoodtill.com/api"
UUID = r"[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}"

# The only requests this script can make.
ALLOWED = (
    ("POST", r"/login"),
    ("GET", r"/outlets"),
    ("GET", r"/registers"),
    ("GET", r"/products"),
    ("GET", r"/external/get_sales"),
    ("GET", r"/external/get_sales_details"),
    ("GET", rf"/sales/{UUID}"),
)

PAGE_SIZE = 50  # Good Till's maximum
MAX_PAGES_PER_DAY = 40
PAUSE_SECONDS = 0.3

# Objects whose keys are the store's own data (such as payment type names), not field names.
KEYS_ARE_DATA = {"sales_payments", "sales_payments_map", "custom_payment_types"}
FIELD_NAME = re.compile(r"[a-z][A-Za-z_]{0,39}(?:_?\d)?")

Json = Any


class ProbeError(Exception):
    """A problem whose message is safe to print: it never holds a value from Good Till."""


# --- Talking to Good Till ---------------------------------------------------------------


class NoRedirects(urllib.request.HTTPRedirectHandler):
    """Never follow a redirect, so the login and token only ever go to Good Till's API."""

    def redirect_request(self, *args: Any, **kwargs: Any) -> None:
        return None


class ReadOnlyClient:
    def __init__(self, base_url: str = BASE_URL) -> None:
        self._base_url = base_url
        self._token: str | None = None
        self._opener = urllib.request.build_opener(NoRedirects)

    def login(self, subdomain: str, username: str, password: str) -> Json:
        body = {"subdomain": subdomain, "username": username, "password": password}
        answer = self._send("POST", "/login", body=body)
        token = answer.get("token") if isinstance(answer, dict) else None
        if not isinstance(token, str) or not token:
            raise ProbeError("Good Till answered the login without a token. Check the details.")
        self._token = token
        return answer

    def get(self, path: str, params: dict[str, str] | None = None) -> Json:
        return self._send("GET", path, params=params)

    def _send(
        self,
        method: str,
        path: str,
        params: dict[str, str] | None = None,
        body: dict[str, str] | None = None,
    ) -> Json:
        if not any(method == m and re.fullmatch(p, path) for m, p in ALLOWED):
            raise ProbeError("Blocked: this script only reads. Nothing was sent.")
        url = self._base_url + path
        if params:
            url += "?" + urllib.parse.urlencode(params)
        headers = {"Accept": "application/json", "User-Agent": "read-only-probe/1.0"}
        data = None
        if body is not None:
            data = json.dumps(body).encode()
            headers["Content-Type"] = "application/json"
        if self._token:
            headers["Authorization"] = f"Bearer {self._token}"
        request = urllib.request.Request(  # noqa: S310 (always BASE_URL)
            url, data=data, headers=headers, method=method
        )
        shown = re.sub(UUID, "<id>", path)
        time.sleep(PAUSE_SECONDS)
        try:
            with self._opener.open(request, timeout=30) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            raise ProbeError(f"{method} {shown} answered HTTP {error.code}.") from None
        except (OSError, http.client.HTTPException):  # no network, a timeout, a dropped connection
            raise ProbeError(f"{method} {shown} could not be reached.") from None
        except ValueError:
            raise ProbeError(f"{method} {shown} did not answer with JSON.") from None


def rows(answer: Json) -> list[dict[str, Json]]:
    """The list of objects under "data", or an empty list."""
    data = answer.get("data") if isinstance(answer, dict) else None
    return [row for row in data if isinstance(row, dict)] if isinstance(data, list) else []


# --- Describing a response without its values -------------------------------------------


def embedded_json(value: Json) -> Json:
    """Good Till stores some objects as JSON text. Returns the object, or None."""
    if isinstance(value, str) and value[:1] in "{[" and value:
        try:
            return json.loads(value)
        except ValueError:
            return None
    return None


def type_name(value: Json) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true/false"
    if isinstance(value, int):
        return "whole number"
    if isinstance(value, float):
        return "decimal"
    if isinstance(value, str):
        if value == "":
            return "empty text"
        if re.fullmatch(UUID, value):
            return "UUID text"
        if re.fullmatch(r"-?\d+(\.\d+)?", value):
            return "number as text"
        if re.fullmatch(r"\d{4}-\d\d-\d\d[ T]\d\d:\d\d(:\d\d)?.*", value):
            return "date and time text"
        if re.fullmatch(r"\d{4}-\d\d-\d\d", value):
            return "date text"
        return "text"
    return "list" if isinstance(value, list) else "object"


def leaves(value: Json, path: str = "", name: str = "") -> Iterator[tuple[str, Json]]:
    """Every (field path, value) pair. Keys that could be data are replaced by <key>."""
    parsed = embedded_json(value)
    if parsed is not None:
        value, path = parsed, f"{path} (JSON text)"
    if isinstance(value, dict) and value:
        for key, child in value.items():
            safe = name not in KEYS_ARE_DATA and FIELD_NAME.fullmatch(str(key))
            label = str(key) if safe else "<key>"
            yield from leaves(child, f"{path}.{label}" if path else label, label)
    elif isinstance(value, list) and value:
        for child in value:
            yield from leaves(child, f"{path}[]", name)
    else:
        yield path, value


def shape(samples: Iterable[Json]) -> dict[str, set[str]]:
    found: dict[str, set[str]] = {}
    for sample in samples:
        for path, value in leaves(sample):
            found.setdefault(path, set()).add(
                f"empty {type_name(value)}" if value in ([], {}) else type_name(value)
            )
    return found


# --- Reading a sale ---------------------------------------------------------------------


def number(value: Json) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def details(sale: dict[str, Json]) -> dict[str, Json]:
    found = sale.get("sales_details")
    return found if isinstance(found, dict) else {}


def lines(sale: dict[str, Json]) -> list[dict[str, Json]]:
    items = details(sale).get("sales_items")
    return [item for item in items if isinstance(item, dict)] if isinstance(items, list) else []


def status(sale: dict[str, Json]) -> str:
    return str(sale.get("order_status") or "").upper()


def is_void(sale: dict[str, Json]) -> bool:
    return "VOID" in status(sale)


def is_refund(sale: dict[str, Json]) -> bool:
    """A sale that gives money or goods back, as opposed to the sale it refunds."""
    if is_void(sale):
        return False
    negative_line = any(number(line.get("quantity")) < 0 for line in lines(sale))
    return negative_line or number(details(sale).get("total")) < 0 or "REFUND" in status(sale)


# --- How long things take --------------------------------------------------------------------

LONDON = ZoneInfo("Europe/London")
WATCH_SECONDS = 5
FINISHED = ("COMPLETED", "VOIDED", "REFUNDED")


def now() -> dt.datetime:
    return dt.datetime.now(dt.UTC)  # noqa: TID251 (runs on its own, without the backend)


def moment(value: Json, zone: dt.tzinfo) -> dt.datetime | None:
    try:
        return dt.datetime.strptime(str(value), "%Y-%m-%d %H:%M:%S").replace(tzinfo=zone)
    except ValueError:
        return None


def item_added(line: dict[str, Json]) -> dt.datetime | None:
    """sequence_no is when the till added the item, in milliseconds, in the documentation."""
    added = number(line.get("sequence_no"))
    return dt.datetime.fromtimestamp(added / 1000, dt.UTC) if 1e12 < added < 1e13 else None


def spread(gaps: list[float]) -> str:
    """The middle and the slow end, never a count. Under 5 sales is too few to describe."""
    if len(gaps) < 5:
        return "too few sales to say"
    ordered = sorted(gaps)
    middle, slow = ordered[len(ordered) // 2], ordered[int(len(ordered) * 0.9)]
    return f"half within {middle:.0f} seconds, nine in ten within {slow:.0f}"


def say_timing(sales: list[dict[str, Json]]) -> None:
    ticket_open: list[float] = []
    stored_after_adding: list[float] = []
    stored_after_paying: list[float] = []
    synced_after_paying: list[float] = []
    stored_early: list[bool] = []
    for sale in sales:
        paid = moment(sale.get("sales_date_time"), LONDON)
        added = [when for line in lines(sale) if (when := item_added(line))]
        # In the documentation's examples created_at is UTC, unlike the sale's own time.
        stored = [when for line in lines(sale) if (when := moment(line.get("created_at"), dt.UTC))]
        synced = [number(line.get("last_sync_date")) for line in lines(sale)]
        if not (paid and added and stored):
            continue
        ticket_open.append((paid - min(added)).total_seconds())
        stored_after_adding.append((min(stored) - min(added)).total_seconds())
        stored_after_paying.append((max(stored) - paid).total_seconds())
        stored_early.append((paid - min(stored)).total_seconds() > 2)
        if max(synced) > 1e9:
            synced_after_paying.append(max(synced) - paid.timestamp())
    print("\n## Timing, from past sales")
    say("First item added to payment", spread(ticket_open))
    say("First item added to stored (created_at)", spread(stored_after_adding))
    say("Payment to last line stored (created_at)", spread(stored_after_paying))
    say("Payment to last sync (last_sync_date)", spread(synced_after_paying))
    say("Sales with a line stored before payment", how_many(stored_early))


class Watch:
    """Looks at the last few minutes again and again, and notes when things first appear."""

    # Good Till documents only the first. The others are guesses, sent as harmless GET filters.
    ASKS: tuple[tuple[str, dict[str, str]], ...] = (
        ("documented listing", {}),
        ("asking for incomplete sales", {"include_incomplete": "1", "include_parked": "1"}),
        ("asking for order_status TAKEN", {"order_status": "TAKEN"}),
        ("asking for order_status PARKED", {"order_status": "PARKED"}),
    )

    def __init__(self, client: ReadOnlyClient, outlet_id: str) -> None:
        self.client = client
        self.outlet_id = outlet_id
        self.known: set[str] = set()
        self.delays: list[float] = []
        self.unpaid_seen: dict[str, bool] = {}  # no entry means Good Till never answered
        self.unpaid_lines: dict[str, list[tuple[Json, Json, Json]]] = {}
        self.unpaid_changed = False

    def look(self, name: str, extra: dict[str, str], *, first: bool) -> None:
        since = now().astimezone(LONDON) - dt.timedelta(minutes=15)
        params = {
            "from": f"{since:%Y-%m-%d %H:%M:%S}",
            "to": f"{since + dt.timedelta(days=1):%Y-%m-%d %H:%M:%S}",
            "timezone": "local",
            "include_voided": "1",
            "limit": str(PAGE_SIZE),
            **extra,
        }
        if self.outlet_id:
            params["outlet_ids[]"] = self.outlet_id
        found = rows(self.client.get("/external/get_sales_details", params))
        self.unpaid_seen.setdefault(name, False)
        for sale in found:
            sale_id = str(sale.get("id"))
            if status(sale) not in FINISHED:
                self.unpaid_seen[name] = True
                content = [
                    (x.get("id"), x.get("quantity"), x.get("is_removed")) for x in lines(sale)
                ]
                before = self.unpaid_lines.setdefault(sale_id, content)
                self.unpaid_changed = self.unpaid_changed or content != before
                continue
            if sale_id not in self.known:
                self.known.add(sale_id)
                paid = moment(sale.get("sales_date_time"), LONDON)
                if paid and not first and status(sale) == "COMPLETED":
                    self.delays.append((now() - paid).total_seconds())

    def run(self, minutes: int) -> None:
        end = now() + dt.timedelta(minutes=minutes)
        turn = 0
        while now() < end:
            left = (end - now()).total_seconds() / 60
            print(f"Watching the till, {left:.0f} minutes left...", file=sys.stderr)
            for name, extra in self.ASKS if turn % 3 == 0 else self.ASKS[:1]:
                try:
                    self.look(name, extra, first=turn == 0)
                except ProbeError as error:
                    print(f"{error} Carrying on.", file=sys.stderr)
            turn += 1
            time.sleep(WATCH_SECONDS)

    def say(self) -> None:
        print("\n## Watching the till live")
        say("Payment to first seen by us", spread(self.delays))
        for name, _ in self.ASKS:
            seen = self.unpaid_seen.get(name)
            say(f"Unpaid tickets show, {name}", "no answer" if seen is None else yes_no(seen))
        changed = self.unpaid_changed if self.unpaid_lines else None
        say("An unpaid ticket's items changed while we watched", yes_no(changed))


def timing_report(client: ReadOnlyClient, login: Json, minutes: int) -> None:
    outlet_id = str(login.get("current_outlet_id") or "")
    probe = Probe(client, outlet_id, 7)
    probe.collect()
    watch = Watch(client, outlet_id)
    if minutes:
        watch.run(minutes)
    print("===== BEGIN E1 TIMING REPORT (safe to share) =====")
    say_timing([sale for sale in probe.sales if not is_void(sale) and not is_refund(sale)])
    if minutes:
        watch.say()
    print("\n===== END E1 TIMING REPORT =====")


# --- The report -------------------------------------------------------------------------


def yes_no(answer: bool | None) -> str:
    return "not seen" if answer is None else "yes" if answer else "no"


def how_many(flags: Iterable[bool]) -> str:
    """all, some, none or not seen: never a count, because counts are business data."""
    seen = set(flags)
    if not seen:
        return "not seen"
    return "some" if len(seen) == 2 else "all" if True in seen else "none"


def say(question: str, answer: str) -> None:
    print(f"- {question}: {answer}")


def print_shape(title: str, samples: list[Json]) -> None:
    print(f"\n## Fields: {title}")
    if not samples:
        print("- not seen")
    for path, types in sorted(shape(samples).items()):
        print(f"- {path or '(whole answer)'}: {' or '.join(sorted(types))}")


class Probe:
    def __init__(self, client: ReadOnlyClient, outlet_id: str, days: int) -> None:
        self.client = client
        self.outlet_id = outlet_id
        self.days = days
        self.sales: list[dict[str, Json]] = []
        self.in_range: list[bool] = []
        self.new_on_next_page: list[bool] = []
        self.newest_first: list[bool] = []
        self.oldest_first: list[bool] = []
        self.right_outlet: list[bool] = []
        self.hit_page_limit = False

    def collect(self) -> None:
        """Read whole days, newest first: a week, then on until a refund and a void turn up."""
        today = now().astimezone(LONDON).date()
        for back in range(self.days):
            print(f"Reading sales, day {back + 1} of up to {self.days}...", file=sys.stderr)
            self._collect_day(today - dt.timedelta(days=back))
            enough = any(map(is_refund, self.sales)) and any(map(is_void, self.sales))
            if back >= 6 and enough:
                break

    def day_filter(self, day: dt.date) -> dict[str, str]:
        params = {
            "from": f"{day} 00:00:00",
            "to": f"{day} 23:59:59",
            "timezone": "local",
            "include_voided": "1",
        }
        if self.outlet_id:
            params["outlet_ids[]"] = self.outlet_id
        return params

    def _collect_day(self, day: dt.date) -> None:
        seen: set[str] = set()
        times: list[str] = []
        for page in range(MAX_PAGES_PER_DAY):
            paging = {"limit": str(PAGE_SIZE), "offset": str(page * PAGE_SIZE)}
            answer = self.client.get(
                "/external/get_sales_details", {**self.day_filter(day), **paging}
            )
            batch = rows(answer)
            if not batch:
                break
            fresh = [sale for sale in batch if str(sale.get("id")) not in seen]
            if page:
                self.new_on_next_page.append(len(fresh) == len(batch))
            if not fresh:
                break
            for sale in fresh:
                seen.add(str(sale.get("id")))
                when = str(sale.get("sales_date_time") or "")
                times.append(when)
                self.in_range.append(when.startswith(str(day)))
                ours = not self.outlet_id or sale.get("outlet_id") == self.outlet_id
                self.right_outlet.append(ours)
                if ours:
                    self.sales.append(sale)
        else:
            self.hit_page_limit = True
        if len(set(times)) > 1:
            self.newest_first.append(times == sorted(times, reverse=True))
            self.oldest_first.append(times == sorted(times))

    def one_sale(self, sale: dict[str, Json]) -> dict[str, Json] | None:
        """The same sale from GET /sales/<id>, which is what a webhook points at."""
        try:
            answer = self.client.get(f"/sales/{sale.get('id')}")
        except ProbeError as error:
            print(f"- {error}")
            return None
        data = answer.get("data") if isinstance(answer, dict) else None
        return data if isinstance(data, dict) else None

    def links(self, sale: dict[str, Json]) -> set[tuple[str, str, str]]:
        """Fields that hold another sale's identifier: (field, what it matches, sale ID)."""
        index: dict[str, tuple[str, str]] = {}
        for other in self.sales:
            other_id = str(other.get("id"))
            if other_id == str(sale.get("id")):
                continue
            index[other_id] = ("another sale's id", other_id)
            if other.get("receipt_no"):
                index[str(other["receipt_no"])] = ("another sale's receipt_no", other_id)
            for line in lines(other):
                if line.get("id"):
                    index[str(line["id"])] = ("another sale's line id", other_id)
        return {(path, *index[str(value)]) for path, value in leaves(sale) if str(value) in index}

    def likely_originals(self, refund: dict[str, Json]) -> list[dict[str, Json]]:
        """Up to 20 latest earlier sales sharing a product with the refund."""
        wanted = {line.get("product_id") for line in lines(refund)} - {None}
        when = str(refund.get("sales_date_time") or "")
        earlier = [
            sale
            for sale in self.sales
            if not is_void(sale)
            and not is_refund(sale)
            and str(sale.get("sales_date_time") or "") <= when
            and wanted & {line.get("product_id") for line in lines(sale)}
        ]
        return sorted(earlier, key=lambda s: str(s.get("sales_date_time")), reverse=True)[:20]


def export_ids(path: str, column: str) -> set[str]:
    try:
        with open(path, newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            if column not in (reader.fieldnames or []):
                raise ProbeError("The product export has no such column. Use --export-column.")
            return {str(row[column]).strip() for row in reader if row[column]}
    except (OSError, UnicodeDecodeError):
        raise ProbeError("The product export could not be read.") from None


def optional_rows(client: ReadOnlyClient, path: str) -> list[dict[str, Json]]:
    """A side list the main answers don't depend on: report a refusal and carry on."""
    try:
        return rows(client.get(path))
    except ProbeError as error:
        print(f"- {error}")
        return []


def report(client: ReadOnlyClient, login: Json, options: argparse.Namespace) -> None:
    exported: set[str] = set()
    if options.product_export:
        exported = export_ids(options.product_export, options.export_column)

    outlet_id = str(login.get("current_outlet_id") or "")
    probe = Probe(client, outlet_id, options.days)
    probe.collect()

    voids = [sale for sale in probe.sales if is_void(sale)]
    refunds = [sale for sale in probe.sales if is_refund(sale)]
    normal = [sale for sale in probe.sales if not is_void(sale) and not is_refund(sale)]

    print("===== BEGIN E1 REPORT (safe to share: no values) =====")
    print("\n## Access")
    say("Login works", "yes")
    outlets = optional_rows(client, "/outlets")
    say("Login sees more than one outlet", yes_no(len(outlets) > 1 if outlets else None))
    say("Sales come only from this login's outlet when asked", how_many(probe.right_outlet))

    print("\n## Listing sales by time (reconciliation poll)")
    say("Sales can be listed by from/to time", yes_no(bool(probe.sales)))
    say("Sales returned fall inside the time asked for", how_many(probe.in_range))
    say("Second and later pages hold only new sales", how_many(probe.new_on_next_page))
    say("Newest first", how_many(probe.newest_first))
    say("Oldest first", how_many(probe.oldest_first))
    if probe.hit_page_limit:
        print("- Some days were cut short at the page limit.")

    print("\n## Products on sale lines")
    sold = [line for sale in normal for line in lines(sale)]
    ids = {str(line["product_id"]) for line in sold if line.get("product_id")}
    products = optional_rows(client, "/products")
    listed = {str(product.get("id")) for product in products}
    say("Lines have a product_id field", how_many("product_id" in line for line in sold))
    say("Lines have product_id filled in", how_many(bool(line.get("product_id")) for line in sold))
    if listed:
        say("Sold product_ids are in Good Till's product list", how_many(i in listed for i in ids))
    if exported:
        say("Sold product_ids are in the POS Pro export", how_many(i in exported for i in ids))
    say(
        "Lines carry a bundle or modifiers",
        how_many(bool(line.get("bundle_products") or line.get("modifiers")) for line in sold),
    )
    say(
        "Lines can have a quantity above 1",
        yes_no(any(number(x.get("quantity")) > 1 for x in sold)),
    )

    print("\n## Till and staff member")
    registers = optional_rows(client, "/registers")
    register_ids = {register.get("id") for register in registers}
    say("Sales have register_id filled in", how_many(bool(s.get("register_id")) for s in normal))
    if register_ids:
        say(
            "register_id is in Good Till's till list",
            how_many(s["register_id"] in register_ids for s in normal if s.get("register_id")),
        )
    say("Sales have staff_id filled in", how_many(bool(s.get("staff_id")) for s in normal))

    full_normal = [full for sale in normal[:3] if (full := probe.one_sale(sale))]
    full_refunds = [full for sale in refunds[:3] if (full := probe.one_sale(sale))]
    full_voids = [full for sale in voids[:2] if (full := probe.one_sale(sale))]
    for field in ("staff_name", "register_name"):
        say(
            f"GET /sales/<id> has {field} filled in",
            how_many(bool(sale.get(field)) for sale in full_normal),
        )

    print("\n## Refunds")
    say("A refund is listed as a sale of its own", yes_no(True if refunds else None))
    returned = [
        line for sale in refunds for line in lines(sale) if number(line.get("quantity")) < 0
    ]
    say("Refund lines have a negative quantity", yes_no(bool(returned) if refunds else None))
    say(
        "Refunded lines have product_id filled in",
        how_many(bool(line.get("product_id")) for line in returned),
    )
    for word in ("COMPLETED", "REFUNDED"):
        say(f"Refund sales have order_status {word}", how_many(status(s) == word for s in refunds))
    links = {link for sale in [*refunds, *full_refunds] for link in probe.links(sale)}
    for path, matches in sorted({(path, matches) for path, matches, _ in links}):
        print(f"- Link back: {path} holds {matches}")
    if refunds and not links:
        print("- Link back: no field on a refund matched another sale in the days read")
    known = {str(sale.get("id")): sale for sale in probe.sales}
    original_ids = sorted({sale_id for _, _, sale_id in links})[:3]
    to_check = [known[sale_id] for sale_id in original_ids]
    if not to_check:  # the link may only be on the original, so look at the likeliest ones
        to_check = [sale for refund in refunds[:3] for sale in probe.likely_originals(refund)]
    checked = [full for sale in to_check if (full := probe.one_sale(sale))]
    originals = checked if links else [sale for sale in checked if sale.get("refunds")]
    say(
        "The original sale's refunds list is filled in",
        how_many(bool(sale.get("refunds")) for sale in originals),
    )

    print("\n## Voids")
    say("Voided sales are listed with include_voided", yes_no(True if voids else None))
    say("Voided sales still have their lines", how_many(bool(lines(sale)) for sale in voids))
    say(
        "Some sales have a status other than COMPLETED, VOIDED or REFUNDED",
        yes_no(any(status(s) not in ("COMPLETED", "VOIDED", "REFUNDED") for s in probe.sales)),
    )

    print_shape("sale in GET /external/get_sales_details", list(normal))
    print_shape("GET /sales/<id>, ordinary sale", list(full_normal))
    base = shape([*normal, *full_normal])
    for title, group in (
        ("refund", [*refunds, *full_refunds]),
        ("refunded original", originals),
        ("voided sale", [*voids, *full_voids]),
    ):
        print(f"\n## Fields or types on a {title} that ordinary sales don't have")
        extra = {path: types - base.get(path, set()) for path, types in shape(group).items()}
        for path, types in sorted(extra.items()):
            if types:
                print(f"- {path}: {' or '.join(sorted(types))}")
        if not any(extra.values()):
            print("- none" if group else "- not seen")
    print_shape("GET /registers", list(registers))
    print_shape("GET /products", list(products))
    print("\n===== END E1 REPORT =====")


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only look at Good Till's API (E1).")
    parser.add_argument("--days", type=int, default=31, help="most days to look back (default 31)")
    parser.add_argument("--product-export", help="POS Pro product export (CSV) to compare IDs with")
    parser.add_argument("--export-column", default="product_id", help="its product ID column")
    parser.add_argument("--timing", action="store_true", help="only measure delays")
    parser.add_argument("--live", type=int, default=0, metavar="MINUTES", help="also watch live")
    options = parser.parse_args()

    def ask(prompt: str) -> str:
        print(prompt, end="", file=sys.stderr, flush=True)
        return input().strip()

    try:
        client = ReadOnlyClient()
        subdomain = ask("Good Till subdomain: ")
        username = ask("Username: ")
        login = client.login(subdomain, username, getpass.getpass("Password (hidden): "))
        if options.timing or options.live:
            timing_report(client, login, max(0, min(options.live, 60)))
        else:
            report(client, login, options)
    except ProbeError as error:
        print(f"Stopped: {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nStopped.", file=sys.stderr)
        return 1
    except Exception as error:  # a traceback or message could hold a value, so show neither
        line = error.__traceback__
        while line and line.tb_next:
            line = line.tb_next
        where = line.tb_lineno if line else "?"
        print(f"Stopped: unexpected {type(error).__name__} at line {where}.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
