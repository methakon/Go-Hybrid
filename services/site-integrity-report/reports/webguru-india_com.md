# Site & email-deliverability report — webguru-india.com
_Generated 2026-12-03 15:42 UTC from passive observation only._

**Verdict:** 0 blocking defect(s), 1 posture item(s).

## 1. What we observed

- Apex A record: 192.124.249.140
- Mail exchanger: 5 alt2.aspmx.l.google., 10 alt3.6, 10 alt4.6, 1 6, 5 alt1.6
- HTTPS: 307 at https://webguru-india.com/
- Certificate days remaining: 41
- SPF: v=spf1 include:_spf.google.com include:zcsend.in ~all
- DMARC: v=DMARC1;p=reject;sp=reject;pct=100;ri=86400;aspf=s;adkim=s;fo=1
- DKIM selectors found: google

## 3. Posture (worth tightening, not broken)

- SPF ends in ~all (softfail), not -all (enforced)

## 4. Why each blocking defect costs money


## 5. Fixed-price remediation

- **DNS & email authentication fix — $129.00** : SPF, DKIM, DMARC records published at the correct values for your existing mail provider, then verified with a live delivery test.
- Deep audit (payment/webhook/config) — priced after a 20-minute look.

Records are published at your DNS host; we supply the exact values and a verification transcript. No shared credentials needed.

_This report contains only information already served publicly by your domain. No testing, scanning, or access beyond that was performed._
