#!/usr/bin/env bash
# Build the browsable static mirror of this repository and deploy it to Cloudflare Pages.
# Requires: python3, `npx wrangler`, and env vars CLOUDFLARE_API_TOKEN / CLOUDFLARE_ACCOUNT_ID.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/.." && pwd)"
DIST="$HERE/dist"
python3 "$HERE/build_pages.py" "$REPO" "$DIST" "$HERE/homepage.html"
cd "$HERE"
npx wrangler pages deploy "$DIST" --project-name=meow-ai-arena --branch=main --commit-dirty=true
