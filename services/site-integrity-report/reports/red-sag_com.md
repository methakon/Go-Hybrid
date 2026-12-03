# Site & email-deliverability report — red-sag.com
_Generated 2026-12-03 15:42 UTC from passive observation only._

**Verdict:** 2 blocking defect(s), 1 posture item(s).

## 1. What we observed

- Apex A record: 13.224.245.2, 13.224.245.79, 13.224.245.40, 13.224.245.63
- Mail exchanger: 4 route2.mx.cloudflare.net, 70 route1.2, 77 route3.2
- HTTPS: 308 at https://red-sag.com/
- Certificate days remaining: 150
- SPF: v=spf1 include:_spf.mx.cloudflare.net ~all
- DMARC: none published
- DKIM selectors found: none

## 2. Blocking defects

- **no DMARC record: no policy, no reporting, weak deliverability**
- **no DKIM key on any probed selector**

## 3. Posture (worth tightening, not broken)

- SPF ends in ~all (softfail), not -all (enforced)

## 4. Why each blocking defect costs money

- No DMARC means no policy and no reporting: you cannot see who is spoofing your domain and you have no instruction for receivers.
- No DKIM key on a probed selector means messages carry no cryptographic signature to validate; combined with the above it drives bulk mail to spam.

## 5. Fixed-price remediation

- **DNS & email authentication fix — $129.00** : SPF, DKIM, DMARC records published at the correct values for your existing mail provider, then verified with a live delivery test.
- Deep audit (payment/webhook/config) — priced after a 20-minute look.

Records are published at your DNS host; we supply the exact values and a verification transcript. No shared credentials needed.

_This report contains only information already served publicly by your domain. No testing, scanning, or access beyond that was performed._
