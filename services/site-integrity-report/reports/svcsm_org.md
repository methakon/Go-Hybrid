# Site & email-deliverability report — svcsm.org
_Generated 2026-12-03 15:42 UTC from passive observation only._

**Verdict:** 1 blocking defect(s), 2 posture item(s).

## 1. What we observed

- Apex A record: 141.95.33.215
- Mail exchanger: 0 
- HTTPS: 200 at https://svcsm.org/
- Certificate days remaining: 66
- SPF: v=spf1 a mx ip4:141.95.33.215 ip6:2001:41d0:700:56d7:0:0:0:1 ~all
- DMARC: v=DMARC1; p=none
- DKIM selectors found: none

## 2. Blocking defects

- **no DKIM key on any probed selector**

## 3. Posture (worth tightening, not broken)

- SPF ends in ~all (softfail), not -all (enforced)
- DMARC p=none only: reporting without enforcement

## 4. Why each blocking defect costs money

- No DKIM key on a probed selector means messages carry no cryptographic signature to validate; combined with the above it drives bulk mail to spam.

## 5. Fixed-price remediation

- **DNS & email authentication fix — $129.00** : SPF, DKIM, DMARC records published at the correct values for your existing mail provider, then verified with a live delivery test.
- Deep audit (payment/webhook/config) — priced after a 20-minute look.

Records are published at your DNS host; we supply the exact values and a verification transcript. No shared credentials needed.

_This report contains only information already served publicly by your domain. No testing, scanning, or access beyond that was performed._
