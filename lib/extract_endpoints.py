"""Pull likely API endpoints out of crawled URLs and fetched JS files."""
import re
import sys
import urllib.request

PATH_RE = re.compile(r"""["'`](/(?:api|v\d+|graphql|rest|internal|admin)[A-Za-z0-9_\-./{}?=&%]*)["'`]""")
URL_HINT = re.compile(r"/(api|v\d+|graphql|rest)(/|$|\?)", re.I)


def fetch(url, timeout=10):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "recon-pipeline/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read(2_000_000).decode(errors="ignore")
    except Exception:
        return ""


def main(urls_file, js_file):
    found = set()
    for line in open(urls_file):
        u = line.strip()
        if u and URL_HINT.search(u):
            found.add(u)
    for line in open(js_file):
        u = line.strip()
        if not u:
            continue
        base = re.match(r"https?://[^/]+", u)
        body = fetch(u)
        for m in PATH_RE.findall(body):
            found.add((base.group(0) if base else "") + m)
    for e in sorted(found):
        print(e)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
