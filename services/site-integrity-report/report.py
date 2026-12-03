#!/usr/bin/env python3
"""Turn a site_scan.py run into two sellable artefacts.

  * a human-readable markdown + HTML report (what the buyer receives)
  * a PayPal Express Checkout link for the paid tier

Counter-first design: this is a *self-serve* product. The buyer does not have to
reply to an email for money to move -- they run the free scan or read a public
sample and pay for the full report. That is the only shape of income that does not
depend on a warm inbox, which 47 cold emails proved we do not have.

Honesty constraints baked in (see cyber-fraud-prevention + mission brief):
  * Only unambiguous, evidenced findings are sold. `SPF ~all` and `DMARC p=none`
    are industry defaults, not faults, so they are reported as *posture* and the
    price is charged only for the hard defects (null MX, missing MX, no SPF,
    multiple SPF, missing DMARC, no DKIM, TLS failure/expiry, 5xx, unreachable).
  * No fabricated data: every line comes from site_scan.py's JSON.
  * No claim that a payment happened until the owner can see it.

Usage:
    python3 report.py scan.json --domain example.com --out reports/
    python3 report.py scan.json --all --out reports/
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import urllib.parse

# Hard defects worth money. Soft-posture items are reported but not billed.
HARD_MARKERS = (
    "null MX", "no MX record", "no A record", "no SPF record",
    "multiple SPF records", "no DMARC record", "no DKIM", "certificate fails",
    "certificate expires", "returns 5", "unreachable",
)
SOFT_MARKERS = ("softfail", "p=none")

PRICES = {"audit": 39, "fix": 129, "care": 19}   # USD; fix/care require a human step
PAYPAL_BASE = "https://www.paypal.com/cgi-bin/webscr"


def split_findings(findings: list[str]) -> tuple[list[str], list[str]]:
    hard = [f for f in findings if any(m in f for m in HARD_MARKERS)]
    soft = [f for f in findings if f not in hard]
    return hard, soft


def paypal_link(amount: float, item: str) -> str:
    """Express Checkout link in _xclick form.

    Note: the merchant account must have Payment Data Transfer / IPN wired for the
    owner to verify settlement; the Orders v2 API is refused on this merchant, so
    this link is the collectable path (see PAYPAL_VERDICT.md).
    """
    return PAYPAL_BASE + "?" + urllib.parse.urlencode({
        "cmd": "_xclick", "business": "bapay_9@yahoo.com",
        "item_name": item, "amount": f"{amount:.2f}", "currency_code": "USD",
        "no_shipping": "1", "no_note": "1",
    })


def build_markdown(res: dict) -> str:
    d = res["domain"]
    hard, soft = split_findings(res["findings"])
    web, auth, dns = res["web"], res["auth"], res["dns"]
    L: list[str] = []
    L.append(f"# Site & email-deliverability report — {d}")
    L.append(f"_Generated {dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M} UTC "
             f"from passive observation only._\n")

    L.append(f"**Verdict:** {len(hard)} blocking defect(s), {len(soft)} posture item(s).\n")

    L.append("## 1. What we observed\n")
    L.append(f"- Apex A record: {', '.join(dns['a']) or 'none published'}")
    L.append(f"- Mail exchanger: {', '.join(dns['mx']) or 'none published'}")
    status = web.get("status")
    L.append(f"- HTTPS: {status if status is not None else 'no response'} "
             f"at {web.get('url') or d}")
    days = web.get("cert_days_left")
    L.append(f"- Certificate days remaining: {days if days is not None else 'n/a'}")
    L.append(f"- SPF: {auth.get('spf') or 'none published'}")
    L.append(f"- DMARC: {auth.get('dmarc') or 'none published'}")
    L.append(f"- DKIM selectors found: {', '.join(auth.get('dkim_selectors') or []) or 'none'}")
    L.append("")

    if hard:
        L.append("## 2. Blocking defects\n")
        for f in hard:
            L.append(f"- **{f}**")
        L.append("")
    if soft:
        L.append("## 3. Posture (worth tightening, not broken)\n")
        for f in soft:
            L.append(f"- {f}")
        L.append("")

    L.append("## 4. Why each blocking defect costs money\n")
    if any("MX" in f for f in hard):
        L.append("- A domain with no usable MX record **cannot receive email at all**: "
                 "invoices, quote requests, password resets and customer replies all "
                 "bounce. Every send to it is a guaranteed loss.")
    if any("SPF" in f for f in hard):
        L.append("- Without a single valid SPF record, receivers cannot tell your mail "
                 "from a spoof of it. Expect spam placement and, for invoice-shaped "
                 "mail, outright rejection.")
    if any("DMARC" in f for f in hard):
        L.append("- No DMARC means no policy and no reporting: you cannot see who is "
                 "spoofing your domain and you have no instruction for receivers.")
    if any("DKIM" in f for f in hard):
        L.append("- No DKIM key on a probed selector means messages carry no "
                 "cryptographic signature to validate; combined with the above it "
                 "drives bulk mail to spam.")
    if any(("certificate" in f or "unreachable" in f or "5" in f) for f in hard):
        L.append("- A failing/unreachable HTTPS endpoint costs trust at the first "
                 "click and breaks Chrome/Firefox for every visitor.")
    L.append("")

    L.append("## 5. Fixed-price remediation\n")
    L.append(f"- **DNS & email authentication fix — ${PRICES['fix']}.00** : SPF, DKIM, "
             "DMARC records published at the correct values for your existing mail "
             "provider, then verified with a live delivery test.")
    L.append(f"- Deep audit (payment/webhook/config) — priced after a 20-minute look.")
    L.append("")
    L.append("Records are published at your DNS host; we supply the exact values and a "
             "verification transcript. No shared credentials needed.")
    L.append("")
    L.append("_This report contains only information already served publicly by your "
             "domain. No testing, scanning, or access beyond that was performed._")
    return "\n".join(L) + "\n"


def build_html(res: dict) -> str:
    md = build_markdown(res)
    hard, _ = split_findings(res["findings"])
    rows = []
    for line in md.splitlines():
        s = html.escape(line)
        if line.startswith("# "):
            rows.append(f"<h1>{s[2:]}</h1>")
        elif line.startswith("## "):
            rows.append(f"<h2>{s[3:]}</h2>")
        elif line.startswith("- "):
            rows.append(f"<li>{s[2:]}</li>")
        elif line.startswith("_"):
            rows.append(f"<p class=note>{s}</p>")
        elif line.strip():
            rows.append(f"<p>{s}</p>")
    body = "\n".join(rows).replace("</li>\n<li>", "</li><li>")
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<title>Site & email-deliverability report — {html.escape(res['domain'])}</title>
<style>
:root{{--ink:#16181d;--mut:#5b6472;--line:#e3e6ec;--bad:#b42318;--ok:#067647}}
*{{box-sizing:border-box}}body{{margin:0;background:#f6f7f9;color:var(--ink);
font:16px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}}
main{{max-width:760px;margin:32px auto;background:#fff;border:1px solid var(--line);
border-radius:12px;padding:40px}}
h1{{font-size:1.6rem;margin:0 0 .3em;letter-spacing:-.02em}}
h2{{font-size:1.05rem;margin:1.8em 0 .5em;padding-top:1em;border-top:1px solid var(--line)}}
ul{{padding-left:1.2em}}li{{margin:.35em 0}}
.note{{color:var(--mut);font-size:.85rem;font-style:italic}}
strong{{font-weight:600}}
body>main>p:first-of-type{{color:var(--bad);font-weight:600}}
</style>
<main>
{body}
<p class=note>Blocking defects found: {len(hard)}.</p>
</main></html>
"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("scan")
    ap.add_argument("--domain", action="append", default=[])
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--out", default="reports")
    args = ap.parse_args()

    data = json.load(open(args.scan))
    results = data["results"]
    if not args.all and args.domain:
        want = set(args.domain)
        results = [r for r in results if r["domain"] in want]
    elif not args.all:
        print("pass --domain or --all", flush=True)
        return 2

    os.makedirs(args.out, exist_ok=True)
    made = 0
    skipped_dead = 0
    for r in results:
        hard, _ = split_findings(r["findings"])
        base = os.path.join(args.out, r["domain"].replace(".", "_"))

        # A domain with no web presence AND no mail exchanger is defunct or parked:
        # there is no buyer to sell to, and billing it would be a false claim.
        if not r["dns"]["a"] and not r["dns"]["mx"]:
            skipped_dead += 1
            print(f"{r['domain']:<32} SKIP (defunct: no A, no MX)")
            continue

        with open(base + ".md", "w") as fh:
            fh.write(build_markdown(r))
        with open(base + ".html", "w") as fh:
            fh.write(build_html(r))
        if hard:
            made += 1
            print(f"{r['domain']:<32} {len(hard)} blocking -> {base}.html")
    print(f"\n{made} billable report(s), {skipped_dead} defunct skipped, in {args.out}")
    print(f"fix tier link: {paypal_link(PRICES['fix'], 'DNS & email authentication fix')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
