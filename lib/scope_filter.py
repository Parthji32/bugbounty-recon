"""Keep only hosts that equal or are subdomains of a root domain in the scope file."""
import sys


def load(path):
    return [l.strip().lower().lstrip("*.") for l in open(path) if l.strip() and not l.startswith("#")]


def in_scope(host, roots):
    host = host.strip().lower().rstrip(".")
    return any(host == r or host.endswith("." + r) for r in roots)


if __name__ == "__main__":
    roots = load(sys.argv[1])
    for line in open(sys.argv[2]):
        if line.strip() and in_scope(line, roots):
            print(line.strip().lower())
