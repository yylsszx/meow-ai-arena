#!/usr/bin/env bash
# Build the interactive SPA + full static mirror and deploy to Cloudflare Pages.
# Layout in dist/:
#   index.html   -> entry, redirects to /app/
#   app/         -> the interactive single-page application (with own assets)
#   mirror.html  -> the original hand-written homepage / file-browser mirror
#   <repo>/...   -> verbatim repository files (replays, docs, code, ...)
# Requires: python3, `npx wrangler`, env vars CLOUDFLARE_API_TOKEN / CLOUDFLARE_ACCOUNT_ID.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/.." && pwd)"
DIST="$HERE/dist"

# 1) build the byte-faithful static mirror of the repository
python3 "$HERE/build_pages.py" "$REPO" "$DIST" "$HERE/homepage.html"

# 2) keep the original mirror homepage available at /mirror.html
cp "$HERE/homepage.html" "$DIST/mirror.html"

# 3) install the interactive SPA at /app/ (its ../ links resolve to repo files)
rm -rf "$DIST/app"
cp -R "$HERE/app" "$DIST/app"

# 4) root index -> SPA entry
cat > "$DIST/index.html" <<'HTML'
<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">
<meta http-equiv="refresh" content="0; url=./app/">
<title>meow-ai-arena</title></head>
<body style="background:#0c0f16;color:#ffbe5a;font-family:system-ui;display:flex;align-items:center;justify-content:center;height:100vh;margin:0">
<a href="./app/" style="color:#ffbe5a;font-size:18px">正在进入 meow-ai-arena 应用… 如未跳转请点击这里</a>
<script>location.replace('./app/')</script></body></html>
HTML

cd "$HERE"
npx wrangler pages deploy "$DIST" --project-name=meow-ai-arena --branch=main --commit-dirty=true
