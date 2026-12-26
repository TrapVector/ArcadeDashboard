# Cloud environment setup

Every Claude Code cloud session on this repo uses one named environment, `arcadedashboard` (personal, linked to `TrapVector/ArcadeDashboard`). Claude created it on 2026-12-18 in milestone 0, with Jeff approving the exact settings. To rebuild it, create it at claude.ai/code → environment selector (under the message box) → **New environment**, with the settings below. Settings move around in the product; if a step doesn't match what you see, ask a session "How do I set up a cloud environment?".

## 1. Name

`arcadedashboard`

## 2. Network access

Limited, with **package managers allowed** (PyPI, npm, apt mirrors) and these hosts:

```
github.com
objects.githubusercontent.com
docs.astral.sh
cloud.google.com
neon.com
www.postgresql.org
apt.postgresql.org
apidoc.thegoodtill.com
support.thegoodtill.com
docs.djangoproject.com
django-ninja.dev
cdn.playwright.dev
playwright.download.prss.microsoft.com
playwright.azureedge.net
react.dev
vite.dev
tailwindcss.com
```

- `github.com`, `objects.githubusercontent.com`: release downloads.
- `docs.astral.sh`, `docs.djangoproject.com`, `django-ninja.dev`, `react.dev`, `vite.dev`, `tailwindcss.com`: docs for the stack.
- `cloud.google.com`, `neon.com`: deploy and pricing docs.
- `www.postgresql.org`, `apt.postgresql.org`: Postgres docs and the PGDG apt repository (Postgres 18 for tests; the base image ships an older one).
- `apidoc.thegoodtill.com`, `support.thegoodtill.com`: Good Till API and webhook docs.
- `cdn.playwright.dev`, `playwright.download.prss.microsoft.com`, `playwright.azureedge.net`: Playwright's browser downloads.

Deliberately **not** allowed: Good Till's and Beyonk's production APIs. Sessions build against fakes and synthetic fixtures. If an install fails, the error names the host it tried; add it here and in the environment.

## 3. Environment variables

```
CI=true
BASH_DEFAULT_TIMEOUT_MS=600000
BASH_MAX_TIMEOUT_MS=1200000
```

`CI=true` makes tools non-interactive. The timeouts give builds and end-to-end runs room (the default is 2 minutes per command). No secrets here.

## 4. Setup script

The contents of `scripts/cloud-setup.sh`: Postgres 18 server binaries from PGDG, Node 26 from nodejs.org, and Playwright's Chromium. The environment holds its own copy, so when the script changes, save it there again (paste it in the environment's settings, or ask a session that runs in this environment to propose it). Project dependencies are installed by the SessionStart hook (`scripts/cloud-install.sh`), so they follow the lockfiles.

## 5. Check it works

After task 1 is merged, start a throwaway session on the repo with this environment and ask:

> Run `make check` and show me the summary lines and one of the tablet screenshots.

A pass shows types, lint, tests, validation and end-to-end all passing. "command not found" or a Postgres error means the setup script didn't run; a blocked host means section 2 needs it.

## What runs in the cloud

Each session gets a fresh Linux machine. It can install packages, run Postgres, build, run tests and a headless Chromium, and look at screenshots. It can't touch the tablets, the tills, or any live system, and it can't tell whether the app is quick enough behind a busy bar: that's Jeff, on the previews.
