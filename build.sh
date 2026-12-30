#!/bin/bash
# Rebuilds index.html from dead-ends.jsx using the same esbuild bundling
# approach the committed index.html was produced with (CJS-bundled React,
# production build, wrapped in the existing HTML shell).
set -e
cd "$(dirname "$0")"

# Needs: node, react, react-dom and esbuild resolvable from NODE_PATH (or
# just `npm install esbuild react react-dom` in this folder and drop NODE_PATH).
ESBUILD="$(command -v esbuild || echo /opt/npm-tools/node_modules/.bin/esbuild)"
NODE_PATH="${NODE_PATH:-/opt/npm-tools/node_modules}"
BUNDLE=/tmp/dead_ends_bundle.js

python3 build/credits.py # the credits in the game come from CREDITS.md

NODE_PATH="$NODE_PATH" "$ESBUILD" build/entry.jsx \
  --bundle --format=iife --jsx=automatic --loader:.jsx=jsx \
  --define:process.env.NODE_ENV='"production"' \
  --outfile="$BUNDLE" --log-level=error

python3 - "$BUNDLE" <<'PY'
import re, sys
bundle_path = sys.argv[1]
with open("index.html", "r", encoding="utf-8") as f:
    html = f.read()
with open(bundle_path, "r", encoding="utf-8") as f:
    bundle = f.read()
# stamp it, so a phone that's still running an old copy can tell
import hashlib
ver = hashlib.md5(bundle.encode()).hexdigest()[:8]
bundle = bundle.replace("%%BUILD%%", ver)
with open("version.txt", "w") as f:
    f.write(ver + "\n")
new_html = re.sub(
    r"(<script>)(.*)(</script></body></html>)",
    lambda m: m.group(1) + bundle + m.group(3),
    html,
    flags=re.S,
)
with open("index.html", "w", encoding="utf-8") as f:
    f.write(new_html)
print("index.html rebuilt:", len(new_html), "bytes")
PY
