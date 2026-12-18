# Business events format

**Version:** DRAFT. Frozen as v1 before M3 (the events API for ArcadeHub).
**Owner:** Jeff. Changes need Jeff's approval and a version bump; Claude doesn't edit this doc without it.

## Purpose

Every action writes one business event, in the same database transaction as the change it records (spec R12). Events are the audit trail, drive live updates to the tablets, and (M3) are ArcadeHub's feed, read by event ID cursor. They record what happened, not field changes.

## Where it lives

The `business_event` table, insert-only (no UPDATE or DELETE, enforced by database permissions). Written only through the service layer.

## Envelope

| Field | Type | Required | Meaning |
| :- | :- | :- | :- |
| `id` | bigint | yes | Increasing; the cursor |
| `type` | text | yes | One of the types below |
| `schema_version` | integer | yes | Version of this type's payload |
| `occurred_at` | timestamp with time zone | yes | When it happened (on the tablet, for queued offline actions) |
| `recorded_at` | timestamp with time zone | yes | When the server stored it |
| `actor_staff_id` | id | no | Who did it; empty for device-only taps (R9) and system actions |
| `device_id` | id | no | Which tablet; empty for system actions (webhooks, polls, imports) |
| `source` | `tablet`, `admin`, `till_webhook`, `till_poll`, `import`, `system` | yes | |
| `subject_id` | id | no | The order, line, note or other record it's about |
| `payload` | JSON | yes | Type-specific fields |
| `client_action_id` | uuid | no | From the tablet; makes queued offline actions safe to resend |

## Types (M1)

| Type | Payload |
| :- | :- |
| `order.received` | till sale ID, till, till staff member, total, line count |
| `line.auto_served` | line, reason (`no_prep`, `not_tracked`) |
| `line.unmapped` | line, till product ID |
| `line.mapped` | line, menu item (back-fill after a mapping, R4) |
| `line.choice_made` | line part, slot, chosen stock item, buzzer number if any |
| `line.choice_changed` | line part, slot, from, to (R15a) |
| `line.part_started` / `line.part_ready` / `line.part_served` | line part, station |
| `line.held` / `line.released` | line part |
| `line.substituted` | original line, new line, menu item handed over |
| `line.voided` | line, till refund ID |
| `capacity.tapped` | change (+1 or −1), count after |
| `capacity.undone` | the tap undone, count after |
| `refill.recorded` | button (popcorn refill, slushie bowl 1/2 refill, new bag, new cup), stock item |
| `refill.undone` | the refill undone |
| `slushie.flavour_changed` | bowl, from flavour, to flavour |
| `day.closed` | trading date, capacity count dropped |
| `note.created` / `note.edited` / `note.archived` / `note.unarchived` | note, version, date, text (on create and edit) |
| `staff.signed_in` | (actor only) |
| `device.registered` / `device.revoked` | device, role |
| `menu.imported` / `calendar.imported` | files, counts added, changed, deactivated |
| `setting.changed` | setting, from, to |

Stock movements are worked out from these events and the recipes at the time; they aren't events themselves.

## Validation rules

1. Every service-layer action writes exactly one event of its type, in the same transaction (tested per action).
2. No code outside the service layer writes the tables events describe (enforced by a test).
3. The app's database role can't UPDATE or DELETE `business_event`.
4. `type` is one of the listed types; `payload` validates against its type's schema.
5. A resent offline action with the same `client_action_id` writes no second event.
6. Events contain no PINs, and no customer details.

## Versioning and migration

Each type has its own `schema_version`. Adding an optional payload field doesn't bump it; any other change does, and consumers handle both versions. Old events are never rewritten.

## Changelog

DRAFT — 2026-12-17 — first draft.
