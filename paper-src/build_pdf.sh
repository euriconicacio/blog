#!/usr/bin/env bash
# Render the paper to PDF by printing the live Jekyll preview page with Chrome
# headless. Single source: the PDF is the real page under @media print (forced
# light sheet, no toggle/footer; see paper.css). The blogprev container must be
# running on 127.0.0.1:4000.
set -euo pipefail
cd "$(dirname "$0")/.."

SLUG="pwnloop-an-autonomous-offensive-engagement-loop-measured-over-one-hundred-lab-machines"
URL="http://127.0.0.1:4000/blog/${SLUG}/"
OUT="assets/images/posts/${SLUG}/pwnloop-field-paper.pdf"

CHROME=""
for c in \
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  "/Applications/Chromium.app/Contents/MacOS/Chromium" \
  "$(command -v google-chrome 2>/dev/null || true)" \
  "$(command -v chromium 2>/dev/null || true)"; do
  [ -n "$c" ] && [ -x "$c" ] && { CHROME="$c"; break; }
done
[ -z "$CHROME" ] && { echo "No Chrome/Chromium found" >&2; exit 1; }

# fail early if the preview is not up
curl -sf -o /dev/null "$URL" || { echo "Preview not reachable at $URL (is blogprev running?)" >&2; exit 1; }

"$CHROME" --headless=new --disable-gpu --no-pdf-header-footer \
  --virtual-time-budget=5000 \
  --print-to-pdf="$OUT" "$URL" 2> >(grep -v -E 'DevTools|Fontconfig|^\[' >&2 || true)

echo "wrote $OUT ($(du -h "$OUT" | cut -f1))"
