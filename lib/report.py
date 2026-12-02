"""Summarize a recon run directory into Markdown."""
import json
import sys
from collections import Counter
from pathlib import Path


def lines(p):
    f = Path(p)
    return [l for l in f.read_text().splitlines() if l.strip()] if f.exists() else []


def main(target, out):
    out = Path(out)
    live = [json.loads(l) for l in lines(out / "live.jsonl")]
    vulns = [json.loads(l) for l in lines(out / "nuclei.jsonl")]
    sev = Counter(v.get("info", {}).get("severity", "unknown") for v in vulns)
    print(f"# Recon report: {target}\n")
    print(f"- Subdomains: {len(lines(out / 'subdomains.txt'))}")
    print(f"- In scope: {len(lines(out / 'in_scope.txt'))}")
    print(f"- Live hosts: {len(live)}")
    print(f"- URLs: {len(lines(out / 'urls.txt'))}")
    print(f"- JS files: {len(lines(out / 'js_files.txt'))}")
    print(f"- API endpoints: {len(lines(out / 'api_endpoints.txt'))}")
    print(f"- Nuclei findings: {len(vulns)} " + str(dict(sev)) + "\n")
    print("## Live hosts\n\n| URL | Status | Title | Tech |\n|---|---|---|---|")
    for h in live[:100]:
        print(f"| {h.get('url','')} | {h.get('status_code','')} | {str(h.get('title',''))[:40]} | {', '.join(h.get('tech', []) or [])[:40]} |")
    if vulns:
        print("\n## Findings (verify manually before reporting)\n")
        for v in vulns:
            i = v.get("info", {})
            print(f"- **{i.get('severity','?').upper()}** {i.get('name','?')} - {v.get('matched-at','')}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
