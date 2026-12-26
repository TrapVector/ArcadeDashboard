# ArcadeDashboard

An always-on tablet web app (PWA) for the staff at Continue Arcades Hemel. Till sales arrive as orders; staff record what was handed over, so every sale breaks down into real stock usage; the bar and kitchen tablets share one queue; capacity and refills are one tap each; and staff leave each other notes on a shared calendar. Every action is recorded as a business event, the audit trail and (later) ArcadeHub's feed. Code and docs are public; business data never goes in this repo.

## Status

Milestone 1 (till orders and trackers on the tablets): see `docs/plan.md`. No deployments yet; production and preview URLs arrive with task 2 (`docs/deploy.md`).

## Docs

- `CLAUDE.md`: rules every Claude Code session follows
- `docs/spec.md`: what it does
- `docs/roadmap.md` and `docs/plan.md`: milestones and the current plan
- `docs/workflow.md`: how work is run
- `docs/before-you-start.md`: accounts, environment and secrets
- `docs/decisions.md`: decisions log
- `docs/menu-import-format.md`, `docs/calendar-import-format.md`, `docs/business-events-format.md`: data contracts
- `setup/`: guides for people (cloud environment, starting sessions)

## Working on it

Each task runs as its own Claude Code cloud session in the `arcadedashboard` environment: see `setup/starting-sessions.md`. Cloud sessions only; there is no local set-up guide.

```
make install    # dependencies
make dev        # Django and Vite dev servers
make check      # everything: types, lint, tests, validation, end-to-end
```

Started from claude-project-seed v0.1.0.
