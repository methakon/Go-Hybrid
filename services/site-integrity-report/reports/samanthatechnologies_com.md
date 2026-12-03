# Site & email-deliverability report — samanthatechnologies.com
_Generated 2026-12-03 15:42 UTC from passive observation only._

**Verdict:** 0 blocking defect(s), 1 posture item(s).

## 1. What we observed

- Apex A record: 91.204.209.35
- Mail exchanger: 10 alt3.aspmx.l.google.!, 5 alt2.=, 5 alt1.=, 1 =, 10 alt4.=
- HTTPS: 200 at https://www.samanthatechnologies.com/
- Certificate days remaining: 52
- SPF: v=spf1 a mx include:spf.hostns.io include:_spf.google.com ~all
- DMARC: v=DMARC1; p=reject; sp=reject; adkim=r; aspf=r; pct=100; fo=0; rf=afrf; ri=86400
- DKIM selectors found: default

## 3. Posture (worth tightening, not broken)

- SPF ends in ~all (softfail), not -all (enforced)

## 4. Why each blocking defect costs money


## 5. Fixed-price remediation

- **DNS & email authentication fix — $129.00** : SPF, DKIM, DMARC records published at the correct values for your existing mail provider, then verified with a live delivery test.
- Deep audit (payment/webhook/config) — priced after a 20-minute look.

Records are published at your DNS host; we supply the exact values and a verification transcript. No shared credentials needed.

_This report contains only information already served publicly by your domain. No testing, scanning, or access beyond that was performed._
