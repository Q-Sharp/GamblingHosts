# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

This repository is a DNS blocklist for gambling sites. The list must work with Pi-hole. The source of the list is the file `hosts`, which has more than 60,000 lines. The script `build_adblock.py` generates `adblock.txt` from `hosts`. The repository has no test suite or CI.

A rule `||example.com^` in `adblock.txt` blocks the domain and all its subdomains. An entry in `hosts` blocks one exact name. Do not edit `adblock.txt` directly.

## Format of `hosts`

- Each line is `0.0.0.0 <domain>`, with one space and one lowercase domain.
- The file has LF line endings, no comments and no blank lines. It ends with a newline.
- A hosts entry matches one exact name and does not include subdomains. Add both `example.com` and `www.example.com`.
- Append new entries at the end of the file. The file starts with a large block that is mostly sorted. The later entries after that block are not sorted.
- Do not sort the full file for a small change. The diff becomes unreadable.
- The list also contains names that do not look like gambling sites, such as `www.business2community.com` and `www.donaukurier.de`. Do not remove an entry only because of its name.

## Commands

Search for a domain before you add it:

```bash
grep -nE ' (www\.)?example\.com$' hosts
```

List malformed lines:

```bash
LC_ALL=C grep -nvE '^0\.0\.0\.0 ([a-z0-9_]([a-z0-9_-]*[a-z0-9_])?\.)+([a-z]{2,}|xn--[a-z0-9-]+)$' hosts
```

List duplicate lines:

```bash
sort hosts | uniq -d
```

Run the two list commands after each change. Both commands must give no output.

Generate `adblock.txt` after each change to `hosts`:

```bash
python3 build_adblock.py
```

Commit `686c860` shows how to fix malformed lines:

- Remove the trailing dot.
- Replace the accented letter with the plain letter.
- Remove the line if it contains an IP address.
