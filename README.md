# Bug Bounty Recon Pipeline

Automated recon for authorized bug bounty targets. Runs in Kali (WSL2); results land in `output/<target>/<timestamp>/`.

## Stages
1. Subdomain enumeration (subfinder)
2. Scope filter (drops out-of-scope hosts)
3. Live host detection (httpx: status, title, tech)
4. URL discovery + JS extraction (katana)
5. API endpoint discovery (regex over URLs and JS)
6. Vulnerability scan (nuclei, medium and above) + Markdown report

## Setup (Kali / WSL2)
```
go install github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest
go install github.com/projectdiscovery/httpx/cmd/httpx@latest
go install github.com/projectdiscovery/katana/cmd/katana@latest
go install github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest
sudo apt install jq
```

## Run
```
cp scope/example.txt scope/duckduckgo.txt   # edit: in-scope roots only
chmod +x recon.sh
RATE=30 ./recon.sh duckduckgo
```
Scope files are text, one root domain per line. Rate limit defaults to 50 req/s: lower it to respect program rules.

## Rules
- Only test assets listed in the program's scope and follow its rate and automation rules.
- Treat nuclei output as leads: reproduce manually before submitting.
