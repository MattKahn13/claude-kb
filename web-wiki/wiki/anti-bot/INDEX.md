# Anti-Bot -- Index

One file per protection system. Each entry:

- What it is, how it detects you.
- Tells (response codes, header patterns, page strings).
- Bypass ladder, cheapest viable → most expensive.
- What does NOT work (anti-patterns specific to this stack).

## Entries

- [[cloudflare]] -- most common WAF; JS challenge + TLS fingerprint + IP reputation
- [[perimeterx]] -- behavioral + device fingerprinting; aggressive
- [[datadome]] -- TLS + behavioral; common on e-commerce
- [[recaptcha]] -- Google's; v2 (clickable) and v3 (invisible scoring)
- [[tls-fingerprinting]] -- JA3/JA4; why `requests` fails where `curl` succeeds
- [[ip-reputation]] -- shared/university NAT IPs accumulate bad reputation

## How to use this section

When [[../escalation-ladders/static-fetch]] or [[../escalation-ladders/js-render]] sends you here, read the entry for the specific stack -- not all of them. Each has its own ladder.

If you don't know which stack a site uses, run `python skills/scraper-doctor/scripts/doctor.py diagnose <url>` first.
