# Site & email-deliverability report — physicsassignmenthelp.com
_Generated 2026-12-03 15:42 UTC from passive observation only._

**Verdict:** 1 blocking defect(s), 2 posture item(s).

## 1. What we observed

- Apex A record: 104.21.40.175, 172.67.155.191
- Mail exchanger: 5 mx1.hostinger.", 10 mx2.=
- HTTPS: 200 at https://www.physicsassignmenthelp.com/
- Certificate days remaining: 64
- SPF: v=spf1 include:_spf.mail.hostinger.com ~all
- DMARC: v=DMARC1; p=none;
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
