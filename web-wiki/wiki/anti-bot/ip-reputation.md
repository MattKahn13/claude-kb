# IP Reputation

Often the dominant factor after fingerprinting. Bot-detection vendors maintain reputation scores per IP, scaled by ASN, hosting type, and recent abuse.

## Tells

- Scraper works from your laptop but fails from EC2/Hetzner/Lambda.
- Works from one home connection but not from university Wi-Fi.
- Works for 100 requests then degrades to 403s without crossing any obvious rate limit.

## Bad IPs (in increasing order of badness)

1. Residential, dynamic -- best.
2. Residential, static -- fine.
3. Mobile carrier -- sometimes good, sometimes flagged due to CGN abuse.
4. Business / commercial colo -- middling.
5. University / shared NAT -- often poisoned; one student abuses, everyone pays.
6. Cloud (AWS, GCP, Azure, Hetzner, OVH) -- usually flagged as datacenter.

## Bypass ladder

1. **Move execution.** If a scraper works locally and fails on a cloud VM, run it locally. Cheap and often sufficient.
2. **Residential proxy.** Bright Data, Smartproxy, etc. Pay per GB. Real residential IPs.
3. **Mobile proxy.** More expensive; necessary when residential isn't enough.

## What does NOT work

- "Datacenter proxy" lists. These are pre-poisoned. If a list is publicly known, the targets know it too.
- Cycling User-Agents on the same IP. Fingerprint isn't the issue; the IP itself is.

## Specific case -- university Wi-Fi

University networks NAT thousands of devices through a small IP pool. Any scraping abuse by other users degrades reputation for everyone. Symptom: scraper works at home, fails at school.

Workaround: run scrapers off-network (cell hotspot, home VPN) or use residential proxy.

## Related

- [[cloudflare]], [[perimeterx]], [[datadome]] -- all use IP reputation as a signal.
- [[../primitives/captcha-handoff]] -- when IP is recoverable via captcha solve.
