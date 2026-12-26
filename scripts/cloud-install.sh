#!/bin/bash
# Installs project dependencies and the Playwright browser in Claude Code cloud sessions.
# Runs from the SessionStart hook in .claude/settings.json. Does nothing on local machines.
# Heavy, rarely changing tools (Postgres 18, Node 26) come from the environment's setup script
# (scripts/cloud-setup.sh), not from here.

if [ "$CLAUDE_CODE_REMOTE" != "true" ]; then
  exit 0
fi

cd "$CLAUDE_PROJECT_DIR" || exit 1

# Node 26 from the setup script, ahead of the machine's own older one, here and in the session.
if [ -x /opt/node26/bin/node ]; then
  export PATH="/opt/node26/bin:$PATH"
  if [ -n "$CLAUDE_ENV_FILE" ]; then
    echo 'export PATH="/opt/node26/bin:$PATH"' >> "$CLAUDE_ENV_FILE"
  fi
fi

# Python dependencies (backend).
if [ -f pyproject.toml ]; then
  command -v uv >/dev/null 2>&1 || pip install --quiet uv
  uv sync --frozen || uv sync || echo "WARNING: uv sync failed; check the environment's network allowlist (setup/cloud-environment.md)."
fi

# Node dependencies (tablet app).
if [ -f web/package.json ]; then
  hashes=web/node_modules/.cloud-install.sha256
  if ! sha256sum --check --status "$hashes" 2>/dev/null; then
    rm -f "$hashes"
    if [ -f web/package-lock.json ]; then
      (cd web && (npm ci || npm install))
    else
      (cd web && npm install)
    fi
    if [ -d web/node_modules ]; then
      sha256sum scripts/cloud-install.sh web/package.json web/package-lock.json > "$hashes" 2>/dev/null || rm -f "$hashes"
    fi
  fi
  # Playwright Chromium matching the pinned version; a fast no-op when already installed.
  if [ -x web/node_modules/.bin/playwright ]; then
    (cd web && env -u PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD npx playwright install chromium) || echo "WARNING: Playwright browser install failed; check the environment's network allowlist (setup/cloud-environment.md)."
  fi
fi

exit 0
