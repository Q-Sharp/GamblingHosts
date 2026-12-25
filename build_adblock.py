#!/usr/bin/env python3
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def parent_domains(domain):
    labels = domain.split(".")
    return (".".join(labels[i:]) for i in range(1, len(labels) - 1))


def without_covered_subdomains(domains):
    return {d for d in domains if not any(p in domains for p in parent_domains(d))}


def main():
    lines = (ROOT / "hosts").read_text(encoding="ascii").splitlines()
    domains = {line.split()[1] for line in lines}
    rules = [f"||{d}^\n" for d in sorted(without_covered_subdomains(domains))]
    (ROOT / "adblock.txt").write_text("".join(rules), encoding="ascii")
    print(f"{len(domains)} hosts entries -> {len(rules)} adblock rules")


if __name__ == "__main__":
    main()
