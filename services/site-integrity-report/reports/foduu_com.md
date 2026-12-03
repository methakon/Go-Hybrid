# Site & email-deliverability report — foduu.com
_Generated 2026-12-03 15:42 UTC from passive observation only._

**Verdict:** 1 blocking defect(s), 1 posture item(s).

## 1. What we observed

- Apex A record: 104.21.32.50, 172.67.183.92
- Mail exchanger: 10 alt4.aspmx.l.google., 5 alt1.., 5 alt2.., 1 ., 10 alt3..
- HTTPS: 200 at https://www.foduu.com/
- Certificate days remaining: 83
- SPF: v=spf1 a include:_spf.google.com ~all
- DMARC: none published
- DKIM selectors found: google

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
