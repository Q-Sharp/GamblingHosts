#!/usr/bin/env python3
import csv
import html
import io
import json
import re
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path
from urllib.parse import urljoin

import build_adblock

ROOT = Path(__file__).resolve().parent
HOSTS = ROOT / "hosts"
ALLOWLIST = ROOT / "allowlist.txt"
MAX_NEW_PER_SOURCE = 800

DOMAIN = re.compile(r"(?:[a-z0-9_](?:[a-z0-9_-]*[a-z0-9_])?\.)+(?:[a-z]{2,}|xn--[a-z0-9-]+)")
DOMAIN_IN_TEXT = re.compile(r"(?<![@\w.-])(?:[a-z0-9-]+\.)+[a-z]{2,}\b")
FILE_NAME = re.compile(r"\.(?:pdf|html|php|js|css|png|jpg|json|xlsx)$")
GAMBLING_NAME = re.compile(
    r"bet|cass?ino|spin|slot|poker|bingo|jackpot|vegas|riches|roulette|blackjack"
    r"|lott|gambl|gaming|igam|sportsbook|dice|wager|888"
)
UK_CHARITY_OR_SUPPLIER = re.compile(
    r"lott|raffle|charit|hospice|gaming|\.gov\.|\.org\.uk$|\.org$|\.ie$|\.co\.za$"
    r"|spinomenal|incentive|affinity|metabetting"
)


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def fetch_text(url):
    return fetch(url).decode("utf-8-sig", errors="replace")


def normalize(value):
    host = re.sub(r"^https?://", "", value.strip().lower()).split("/")[0]
    return host.rstrip(".").removeprefix("www.")


def visible_text(page):
    without_code = re.sub(r"<(script|style).*?</\1>", "", page, flags=re.S)
    return html.unescape(re.sub(r"<[^>]+>", "\n", without_code)).lower()


def domains_on_page(url):
    found = DOMAIN_IN_TEXT.findall(visible_text(fetch_text(url)))
    return {d for d in found if not FILE_NAME.search(d)}


def esbk():
    page_url = "https://www.esbk.admin.ch/en/unauthorised-online-games"
    links = re.findall(r'href="([^"]*sperrliste-(\d{4}-\d{2}-\d{2})-dfi\.pdf)"', fetch_text(page_url))
    newest, _ = max(links, key=lambda link: link[1])
    with tempfile.NamedTemporaryFile(suffix=".pdf") as pdf:
        pdf.write(fetch(urljoin(page_url, newest)))
        pdf.flush()
        text = subprocess.run(
            ["pdftotext", "-layout", pdf.name, "-"], check=True, capture_output=True, text=True
        ).stdout
    return set(re.findall(r"^\s*(\S+)\s+\d\d\.\d\d\.\d{4}\s*$", text, flags=re.M))


def gespa():
    lines = fetch_text("https://blocklist.gespa.ch/gespa_blocklist.txt").splitlines()
    return {line for line in lines if line and not line.startswith("#")}


def ukgc():
    url = "https://www.gamblingcommission.gov.uk/downloads/business-licence-register-domain-names.csv"
    rows = csv.DictReader(io.StringIO(fetch_text(url)))
    active = {normalize(r["Domain Name"]) for r in rows if r["Status"].lower() != "inactive"}
    return {d for d in active if GAMBLING_NAME.search(d) and not UK_CHARITY_OR_SUPPLIER.search(d)}


def ggl():
    url = "https://www.gluecksspiel-behoerde.de/de/fuer-spielende/uebersicht-erlaubter-anbieter-whitelist"
    lines = (line.strip() for line in visible_text(fetch_text(url)).splitlines())
    return {line for line in lines if re.fullmatch(r"(?:[a-z0-9-]+\.)+de(?:/\S*)?", line)}


def anjouan():
    licences = json.loads(fetch_text("https://vantegris.com/data/anjouan.json"))
    rows = max((v for v in licences.values() if isinstance(v, list)), key=len)
    casinos, suppliers = set(), set()
    for row in rows:
        target = casinos if "b2c" in str(row.get("type")).lower() else suppliers
        target.update(row.get("domains") or [])
    return casinos | {d for d in suppliers if GAMBLING_NAME.search(d)}


def mga_warnings():
    return domains_on_page("https://www.mga.org.mt/player-hub/unauthorised-urls/")


def isle_of_man():
    return domains_on_page("https://www.isleofmangsc.com/gambling/supervision/online-gambling-licensee-register/")


def kahnawake():
    return domains_on_page("https://gamingcommission.ca/interactive-gaming/permit-holders/")


def kahnawake_warnings():
    return domains_on_page("https://gamingcommission.ca/interactive-gaming/unlicensed-urls/")


def alderney():
    return domains_on_page("https://www.gamblingcontrol.org/applications-guidance/egambling-licensees")


MINIMUM_DOMAINS = {
    esbk: 3000,
    gespa: 700,
    ukgc: 300,
    ggl: 120,
    anjouan: 2500,
    mga_warnings: 200,
    isle_of_man: 30,
    kahnawake: 120,
    kahnawake_warnings: 3,
    alderney: 50,
}


def is_allowed(domain, allowlist):
    return any(a == domain or a.endswith("." + domain) for a in allowlist)


def new_domains(candidates, known, allowlist):
    normalized = {normalize(c) for c in candidates}
    return {d for d in normalized if DOMAIN.fullmatch(d) and d not in known and not is_allowed(d, allowlist)}


def collect(known, allowlist):
    added, failures = set(), []
    for source, minimum in MINIMUM_DOMAINS.items():
        try:
            candidates = source()
        except Exception as error:
            failures.append(f"{source.__name__}: {type(error).__name__}: {error}")
            continue
        new = new_domains(candidates, known, allowlist)
        print(f"{source.__name__}: {len(candidates)} domains, {len(new)} new")
        if len(candidates) < minimum:
            failures.append(f"{source.__name__}: {len(candidates)} domains, expected at least {minimum}")
        elif len(new) > MAX_NEW_PER_SOURCE:
            failures.append(f"{source.__name__}: {len(new)} new domains, limit is {MAX_NEW_PER_SOURCE}")
        else:
            added |= new
    return added, failures


def main():
    known = {line.split()[1] for line in HOSTS.read_text(encoding="ascii").splitlines()}
    allowlist = set(ALLOWLIST.read_text(encoding="ascii").split())
    added, failures = collect(known, allowlist)
    names = [n for d in sorted(added) for n in (d, f"www.{d}") if n not in known]
    with HOSTS.open("a", encoding="ascii") as hosts:
        hosts.writelines(f"0.0.0.0 {n}\n" for n in names)
    print(f"added {len(added)} domains")
    build_adblock.main()
    for failure in failures:
        print(f"::error::{failure}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
