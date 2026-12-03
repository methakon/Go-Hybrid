# Site & email-deliverability report — fixnhour.com
_Generated 2026-12-03 15:42 UTC from passive observation only._

**Verdict:** 1 blocking defect(s), 1 posture item(s).

## 1. What we observed

- Apex A record: 38.109.10.78
- Mail exchanger: 20 mx2.zoho.in, 50 mx3.0, 10 mx.0
- HTTPS: 200 at https://fixnhour.com/
- Certificate days remaining: 62
- SPF: v=spf1 include:zoho.in ~all
- DMARC: none published
- DKIM selectors found: s2

## 2. Blocking defects

- **no DMARC record: no policy, no reporting, weak deliverability**

## 3. Posture (worth tightening, not broken)

- SPF ends in ~all (softfail), not -all (enforced)

## 4. Why each blocking defect costs money

- No DMARC means no policy and no reporting: you cannot see who is spoofing your domain and you have no instruction for receivers.

## 5. Fixed-price remediation

- **DNS & email authentication fix — $129.00** : SPF, DKIM, DMARC records published at the correct values for your existing mail provider, then verified with a live delivery test.
- Deep audit (payment/webhook/config) — priced after a 20-minute look.

Records are published at your DNS host; we supply the exact values and a verification transcript. No shared credentials needed.

_This report contains only information already served publicly by your domain. No testing, scanning, or access beyond that was performed._
