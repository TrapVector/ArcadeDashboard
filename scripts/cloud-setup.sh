#!/bin/bash
# Setup script for the `arcadedashboard` cloud environment: Postgres 18, Node 26 and Playwright's
# Chromium. The environment holds a copy of this file, so after changing it, save it there too
# (setup/cloud-environment.md). Runs as root when a session's machine is first built. Safe to re-run.
# Project dependencies are installed by scripts/cloud-install.sh instead, so they follow the lockfiles.
set -euo pipefail

NODE_VERSION=26.15.1       # Same as .node-version.
PLAYWRIGHT_VERSION=1.66.0  # Same as web/package.json.

# Postgres 18 server, from the PostgreSQL project's own packages (PGDG).
if [ ! -x /usr/lib/postgresql/18/bin/postgres ]; then
  install -d /etc/apt/keyrings
  curl -fsSL --retry 3 https://apt.postgresql.org/pub/repos/apt/ACCC4CF8.asc -o /etc/apt/keyrings/pgdg.asc
  codename=$(. /etc/os-release && echo "$VERSION_CODENAME")
  echo "deb [signed-by=/etc/apt/keyrings/pgdg.asc] https://apt.postgresql.org/pub/repos/apt $codename-pgdg main" \
    > /etc/apt/sources.list.d/pgdg.list
  # One of the machine's own sources may be blocked; the install below fails if anything's missing.
  apt-get update -qq || true
  # Tests start their own server, so don't create and start a default one.
  mkdir -p /etc/postgresql-common/createcluster.d
  echo "create_main_cluster = false" > /etc/postgresql-common/createcluster.d/no-main.conf
  DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends postgresql-18
fi

# Node 26, checked against its published checksum. cloud-install.sh puts it on the PATH.
if [ "$(/opt/node26/bin/node --version 2>/dev/null || true)" != "v$NODE_VERSION" ]; then
  archive=node-v$NODE_VERSION-linux-x64.tar.xz
  work=$(mktemp -d)
  curl -fsSL --retry 3 "https://nodejs.org/dist/v$NODE_VERSION/$archive" -o "$work/$archive"
  curl -fsSL --retry 3 "https://nodejs.org/dist/v$NODE_VERSION/SHASUMS256.txt" -o "$work/SHASUMS256.txt"
  (cd "$work" && grep " $archive\$" SHASUMS256.txt | sha256sum --check --quiet)
  rm -rf /opt/node26
  mkdir -p /opt/node26
  tar -xJf "$work/$archive" -C /opt/node26 --strip-components=1
  rm -rf "$work"
fi

# Playwright's Chromium, matching the pinned version.
export PATH="/opt/node26/bin:$PATH"
env -u PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD npx --yes "playwright@$PLAYWRIGHT_VERSION" install chromium
