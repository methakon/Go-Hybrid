# Site & email-deliverability report — shirsendu.com
_Generated 2026-12-03 15:42 UTC from passive observation only._

**Verdict:** 0 blocking defect(s), 2 posture item(s).

## 1. What we observed

- Apex A record: 209.42.31.43
- Mail exchanger: 1 aspmx.l.google., 10 alt4.-, 10 alt3.-, 5 alt1.-, 5 alt2.-
- HTTPS: 200 at https://shirsendu.com/
- Certificate days remaining: 60
- SPF: v=spf1 +a +mx +ip4:209.42.31.43 include:spf.mysecurecloudhost.com +ip4:107.178.111.178 +ip4:192.110.165.154 +include:relay.mailchannels.net ~all
- DMARC: v=DMARC1; p=none;
- DKIM selectors found: default, google

## 3. Posture (worth tightening, not broken)

- SPF ends in ~all (softfail), not -all (enforced)
- DMARC p=none only: reporting without enforcement

## 4. Why each blocking defect costs money


## 5. Fixed-price remediation

- **DNS & email authentication fix — $129.00** : SPF, DKIM, DMARC records published at the correct values for your existing mail provider, then verified with a live delivery test.
- Deep audit (payment/webhook/config) — priced after a 20-minute look.

Records are published at your DNS host; we supply the exact values and a verification transcript. No shared credentials needed.

_This report contains only information already served publicly by your domain. No testing, scanning, or access beyond that was performed._
