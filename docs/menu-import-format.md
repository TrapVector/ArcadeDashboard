# Menu import format

**Version:** v1 (agreed 2026-12-17)
**Owner:** Jeff. Changes need Jeff's approval and a version bump; Claude doesn't edit this doc without it.

## Purpose

Loads what the app needs to break till sales down into stock: till products, stock items, menu items and their recipes, choice groups, and the mapping from each till product to a menu item (spec R28–R30, R2, R4).

Produced by Jeff: the POS Pro product export, plus tabs in the stock system spreadsheet that add stock IDs and recipes. Consumed by the admin site's import page, which a Manager runs.

## Where it lives

Never in the repo. Jeff downloads each tab as a CSV (UTF-8, comma-separated, header row) and uploads them together on the admin site's import page. The repo holds only synthetic examples in `docs/examples/menu-import/`.

| File | Source | Holds |
| :- | :- | :- |
| `products.csv` | POS Pro product export, unchanged | Till products |
| `stock_items.csv` | Stock system tab | Stock items, by the stock sheet's IDs |
| `menu_items.csv` | Stock system tab | Menu items: name, station, lead time, holding limit |
| `components.csv` | Stock system tab | Fixed stock used by each menu item |
| `choice_groups.csv` | Stock system tab | Groups of interchangeable options ("Soft drinks") |
| `choice_options.csv` | Stock system tab | The options in each group, each a stock item |
| `choice_slots.csv` | Stock system tab | Which groups a menu item needs a choice from, and how many |
| `till_mappings.csv` | Stock system tab | Till product → menu item, or `not_tracked` |

A partial upload is allowed (for example a new `products.csv` only); files not uploaded are left as they are.

## Fields

**`products.csv`** (POS Pro export). Only these columns are read; any others are ignored, so the export can be uploaded as it comes.

| Field | Type | Required | Meaning |
| :- | :- | :- | :- |
| `product_id` | text | yes | POS Pro's product ID. The key a Good Till sale line carries. |
| `product_name` | text | yes | Name on the till |
| `display_name` | text | no | Shown on order cards if set, else `product_name` |
| `category` | text | no | For filtering in the admin site |
| `is_child_product` | `0`/`1` | no | Variant of a parent product |
| `parent_product_name` | text | no | The parent, for variants |
| `active` | `0`/`1` | yes | Inactive products are kept but hidden |

**`stock_items.csv`**

| Field | Type | Required | Meaning |
| :- | :- | :- | :- |
| `stock_id` | text | yes | The stock sheet's ID |
| `name` | text | yes | "Fanta Orange 330ml" |
| `unit` | text | yes | Counting unit: `each`, `g`, `ml`, `portion` |
| `active` | `0`/`1` | yes | |

**`menu_items.csv`**

| Field | Type | Required | Meaning |
| :- | :- | :- | :- |
| `menu_item_id` | text | yes | Chosen by Jeff, stable ("meal-deal") |
| `name` | text | yes | Staff name ("Meal Deal") |
| `active` | `0`/`1` | yes | |

**`components.csv`** (one row per stock item per station)

| Field | Type | Required | Meaning |
| :- | :- | :- | :- |
| `menu_item_id` | text | yes | |
| `stock_id` | text | yes | |
| `quantity` | number > 0 | yes | In the stock item's unit |
| `station` | `bar` / `kitchen` / blank | no | Where it's prepared; blank means handed over with no prep |
| `lead_time_min` | integer ≥ 0 | no | Prep time (used by the M2 planner) |
| `holding_limit_min` | integer > 0 | no | How long it can be held once ready |

**`choice_groups.csv`**: `group_id`, `name`.
**`choice_options.csv`**: `group_id`, `stock_id`, `label` (button text), `display_order` (integer).
**`choice_slots.csv`**: `menu_item_id`, `group_id`, `count` (integer ≥ 1), `station` (as in components).
**`till_mappings.csv`**: `product_id`, `menu_item_id` (or the literal `not_tracked`), `quantity` (integer ≥ 1, default 1: a "2 for" product maps to 2).

## Validation rules

Each rule is numbered and gets a passing and a failing test fixture. The validator reports the file, row, field and problem in plain words. An import is all or nothing: if any rule fails, nothing is saved.

1. Every required column is present in each uploaded file; unknown columns in `products.csv` are ignored, in other files they are an error.
2. IDs are unique within their file (`product_id`, `stock_id`, `menu_item_id`, `group_id`).
3. Every `stock_id`, `menu_item_id`, `group_id` and `product_id` referenced exists, in the upload or already in the app.
4. Quantities and counts are positive; times are whole minutes ≥ 0.
5. `station` is `bar`, `kitchen` or blank.
6. A menu item has at least one component or choice slot.
7. A choice group has at least one option.
8. Every active till product has a mapping after the import; any that don't are listed as warnings and become unmapped-product alerts (spec R4). This is a warning, not a failure.
9. Re-importing the same files changes nothing (no events written).
10. A dry run shows, per file, what would be added, changed and deactivated, before anything is saved.
11. Nothing is deleted: a row missing from a later upload is deactivated, not removed.

## Example

See `docs/examples/menu-import/` (synthetic).

## Versioning and migration

The format version is this document's version. A change that adds an optional column is a minor change; anything else bumps the version, and the importer rejects files it can't read with a message naming the version it expects.

## Changelog

v1 — 2026-12-17 — first agreed version.
