#!/usr/bin/env bash
# Bug Bounty Recon Pipeline - run inside Kali/WSL2.
# Usage: ./recon.sh <target-name>   (scope file: scope/<target-name>.txt, one root domain per line)
# Only run against programs where you are explicitly authorized (HackerOne/Bugcrowd scope).
set -euo pipefail

TARGET="${1:?usage: ./recon.sh <target-name>}"
SCOPE="scope/${TARGET}.txt"
OUT="output/${TARGET}/$(date +%Y%m%d_%H%M)"
RATE="${RATE:-50}"           # requests/sec cap, keep polite
THREADS="${THREADS:-20}"

[ -s "$SCOPE" ] || { echo "[!] missing or empty scope file: $SCOPE"; exit 1; }
mkdir -p "$OUT"
need() { command -v "$1" >/dev/null 2>&1 || { echo "[!] missing tool: $1"; MISSING=1; }; }
MISSING=0
for t in subfinder httpx katana nuclei jq; do need "$t"; done
[ "$MISSING" = 0 ] || { echo "Install missing tools (see README) and re-run."; exit 1; }

log() { echo "[$(date +%H:%M:%S)] $*" | tee -a "$OUT/run.log"; }

log "1/6 Subdomain enumeration"
subfinder -dL "$SCOPE" -silent -all | sort -u > "$OUT/subdomains.txt"
log "    $(wc -l < "$OUT/subdomains.txt") subdomains"

log "2/6 Scope filter (drop anything outside scope)"
python3 lib/scope_filter.py "$SCOPE" "$OUT/subdomains.txt" > "$OUT/in_scope.txt"
log "    $(wc -l < "$OUT/in_scope.txt") in scope"

log "3/6 Live host detection"
httpx -l "$OUT/in_scope.txt" -silent -threads "$THREADS" -rate-limit "$RATE" \
      -status-code -title -tech-detect -json > "$OUT/live.jsonl"
jq -r '.url' "$OUT/live.jsonl" | sort -u > "$OUT/live_urls.txt"
log "    $(wc -l < "$OUT/live_urls.txt") live"

log "4/6 URL discovery + JS file extraction"
katana -list "$OUT/live_urls.txt" -silent -jc -d 2 -rl "$RATE" > "$OUT/urls.txt" || true
grep -Ei '\.js(\?|$)' "$OUT/urls.txt" | sort -u > "$OUT/js_files.txt" || true
log "    $(wc -l < "$OUT/urls.txt") urls, $(wc -l < "$OUT/js_files.txt") js files"

log "5/6 API endpoint discovery"
python3 lib/extract_endpoints.py "$OUT/urls.txt" "$OUT/js_files.txt" > "$OUT/api_endpoints.txt"
log "    $(wc -l < "$OUT/api_endpoints.txt") endpoints"

log "6/6 Vulnerability scan (nuclei, medium+ severity only)"
nuclei -l "$OUT/live_urls.txt" -severity medium,high,critical -rl "$RATE" -silent \
       -jsonl -o "$OUT/nuclei.jsonl" || true

python3 lib/report.py "$TARGET" "$OUT" > "$OUT/REPORT.md"
log "Done. Report: $OUT/REPORT.md"
