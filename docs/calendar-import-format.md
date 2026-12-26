# Calendar import format

**Version:** v1 (agreed 2026-12-17)
**Owner:** Jeff. Changes need Jeff's approval and a version bump; Claude doesn't edit this doc without it.

## Purpose

Gives each date its day profile (spec R31): school periods and bank holidays. Produced by Claude from ArcadeHub's `v_calendar` view; consumed by the admin site's import page. A sync from ArcadeHub may replace it later.

## Where it lives

One CSV file, uploaded in the admin site. It holds no business data, so a synthetic example is in `docs/examples/calendar.csv`.

## Fields

ArcadeHub's `v_calendar` export, as it comes. Only these columns are read; others are ignored.

| Field | Type | Required | Meaning |
| :- | :- | :- | :- |
| `date` | `YYYY-MM-DD` | yes | |
| `is_bank_holiday` | `true`/`false` | yes | England and Wales |
| `bank_holiday_name` | text | no | |
| `school_period` | `term`, `half_term`, `holiday`, `inset`, `unknown` | yes | Hertfordshire |

**Day profile** (worked out, not imported):
- **Term-time weekday:** Monday to Friday, not a bank holiday, `school_period` is `term`.
- **Weekend or holiday:** Saturday, Sunday, a bank holiday, or a weekday in `half_term`, `holiday` or `inset`.
- **Unknown:** `school_period` is `unknown` or the date isn't imported.

## Validation rules

1. Required columns are present.
2. `date` is a valid date, unique in the file.
3. `school_period` and `is_bank_holiday` take only the listed values.
4. A later import overwrites the same dates; dates not in the file are unchanged.
5. Re-importing the same file changes nothing.

## Example

`docs/examples/calendar.csv`.

## Versioning and migration

As for the menu import format.

## Changelog

v1 — 2026-12-17 — first agreed version.
