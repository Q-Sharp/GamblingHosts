# GamblingHosts

This repository is a DNS blocklist for gambling sites. It contains online casinos, betting sites, slot providers, crypto casinos and gambling affiliate sites.

## Use the list

Add one of these addresses to your DNS blocker:

| Format | Address | Effect |
|---|---|---|
| Adblock | `https://raw.githubusercontent.com/Q-Sharp/GamblingHosts/main/adblock.txt` | Blocks each domain and all its subdomains |
| Hosts | `https://raw.githubusercontent.com/Q-Sharp/GamblingHosts/main/hosts` | Blocks only the exact names in the list |

Use the Adblock format for Pi-hole and AdGuard Home. Use the hosts format if your blocker does not support the Adblock format.

## Sources

A GitHub workflow reads these sources each day and adds new domains:

| Source | Content |
|---|---|
| [ESBK, Switzerland](https://www.esbk.admin.ch/en/unauthorised-online-games) | Blocked sites |
| [Gespa, Switzerland](https://blocklist.gespa.ch/gespa_blocklist.txt) | Blocked sites |
| [Gambling Commission, Great Britain](https://www.gamblingcommission.gov.uk/downloads/business-licence-register-domain-names.csv) | Domains of licensees |
| [GGL, Germany](https://www.gluecksspiel-behoerde.de/de/fuer-spielende/uebersicht-erlaubter-anbieter-whitelist) | Permitted operators |
| [MGA, Malta](https://www.mga.org.mt/player-hub/unauthorised-urls/) | Unauthorised sites |
| [Isle of Man](https://www.isleofmangsc.com/gambling/supervision/online-gambling-licensee-register/) | Domains of licensees |
| [Alderney](https://www.gamblingcontrol.org/applications-guidance/egambling-licensees) | Domains of licensees |
| [Vantegris](https://vantegris.com/data/anjouan/) | Domains of Anjouan licensees |

The list also contains domains from the [Kahnawake Gaming Commission](https://gamingcommission.ca/interactive-gaming/permit-holders/) and from manual searches. The workflow does not update these domains.

## Attribution

The Anjouan data comes from the [Anjouan licence register dataset](https://vantegris.com/data/anjouan/) by Vantegris. Its licence is [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This repository uses only the domains, filters them and converts them to blocklist formats.

## Report an error

Open an [issue](https://github.com/Q-Sharp/GamblingHosts/issues) if the list blocks a site that is not a gambling site.
