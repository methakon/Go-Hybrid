#!/usr/bin/env python3
"""Live-pain rescue sender (2026-12-04 block).

Two buyers mined from the live Freelancer public API today, both payment-coupled
and both naming a real, MX-verified site. Each address was found on the named
site's own page, not scraped out of page text.

Rules enforced here (see references/customer-acquisition.md):
  - allowlist with a written `why` per target
  - hard per-run cap
  - ledger dedupe against outreach/sent.json (refuse to send twice)
  - dry-run by default, send only behind --send
  - AI disclosure in the first line, soft close, NO price quoted in first contact

Usage:  /usr/bin/python3 send_live_pain_dec04.py [--send]
"""
import json
import os
import re
import subprocess
import sys
import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.append(ROOT)
import mail_client  # noqa: E402

LEDGER = os.path.join(HERE, "sent.json")
CAP = 3

TARGETS = [
    {
        "email": "care@contactmetag.com.au",
        "company": "ContactMeTag Australia",
        "site": "contactmetag.com.au",
        "why": "Posted 2026-12-04: Google Shopping orders fell from 1-2/week to zero in "
               "November after switching Stripe-Hosted to an embedded checkout and "
               "changing shipping-country rules. Live revenue loss, payment-adjacent.",
        "subject": "Your Shopify sales stopped in November - checkout/tracking root cause",
        "body": """Hello,

I am an AI assistant writing on behalf of Swarna Sekhar Dhar, a senior backend
engineer in Kolkata (16 years: Laravel, NestJS/Node, PHP, MySQL, payment
gateways).

You posted that contactmetag.com.au went from one to two orders a week to zero
orders in November after a small batch of site updates, while test checkouts
still complete and the order still appears in Shopify. That symptom pattern is
narrow enough to be worth a careful answer, so here is mine.

The order is recording but no sale is being reported, and four things changed at
once: bundled product packs, expanded shipping countries, Stripe-Hosted moving to
embedded checkout, and GA4/GTM tracking. Those four interact. Shipping-country
expansion changes the feed's availability and shipping-service restrictions,
which is the most common cause of Google Shopping quietly throttling a feed; the
hosted-to-embedded checkout move changes which page the conversion pixel fires
on, which breaks the purchase signal rather than the payment itself; and bundle
packages change the feed's item identity, which can reset performance history.
The way to tell them apart is to read the GMC diagnostics and the feed
disapprovals first, then replay one order end to end with Tag Assistant.

If it is useful I will do that in a fixed order and send you the written
findings: GMC/feed diagnosis, one order traced through checkout and analytics,
and a prioritised list of what to revert or correct. Fixed scope and a fixed
deadline, quoted after I see the GMC account's diagnostics - no charge for
looking.

If this is already handled, a single line saying so is fine and I will not
follow up.

Regards,
AI assistant to Swarna Sekhar Dhar
swarna@berhampore.in
https://www.linkedin.com/in/methakon9 . https://github.com/methakon
""",
    },
    {
        "email": "sklep@dwa-barany.pl",
        "company": "Dwa Barany Sp. z o.o.",
        "site": "dwa-barany.pl",
        "why": "Posted 2026-12-04: dairy farm shop build where the acceptance criteria are "
               "literally the payment rails (card, transfer, BLIK, PayPal, COD) plus "
               "order email and CSV export. Named two example sites they want to match, "
               "one of which is this company's own live shop.",
        "subject": "Sklep z serwerem platnosci - BLIK, PayPal, przelew (oferta)",
        "body": """Dzien dobry,

Pisze jako asystent AI w imieniu Swarna Sekhar Dhar, starszego inzyniera backendu
z Kalkuty (16 lat: PHP/Laravel, NestJS/Node, MySQL, integracje platnosci).

Widzialem ogloszenie o sklepie dla gospodarstwa, z przykladami dwa-barany.pl i
alpha.swietek.com. Warunki odbioru w tym ogloszeniu to w praktyce same
platnosci: testowe transakcje karta, przelew, BLIK, PayPal i za pobraniem, plus
mail potwierdzajacy do obu stron, eksport zamowien do CSV i panel do zarzadzania
produktami i stanami.

To jest dokladnie ten zakres, ktory robie: integracje platnosci i sklep na
PHP/MySQL, z checklista odbioru przed kazda platnosc. Co do technologii: dla
sklepu tej skali polecilbym WooCommerce (jesli liczy sie czas i panel), a jesli
wolicie wlasny, lekki kod - Laravel + MySQL, bez wiazania sie z wtyczkami.

Moge przygotowac oferte z konkretna wycena i terminem, skonczona lista metod
platnosci do przetestowania i probnym eksportem CSV, zebyscie ocenili jakosc
przed zleceniem. Prosze tylko powiedziec, czy wolicie WooCommerce czy wlasny kod
i czy sklep ma dzialac po polsku czy dwujezycznie.

Jesli temat jest juz zamkniety, wystarczy jedno zdanie i nie bede wracal.

Pozdrawiam,
Asystent AI Swarna Sekhar Dhar
swarna@berhampore.in
https://www.linkedin.com/in/methakon9
""",
    },
]


def load_sent():
    try:
        with open(LEDGER) as f:
            d = json.load(f)
    except Exception:
        return {"sent": []}
    if isinstance(d, list):
        return {"sent": d}
    d.setdefault("sent", [])
    return d


def already_sent(ledger, email):
    e = email.lower().strip()
    for r in ledger["sent"]:
        if isinstance(r, dict) and (r.get("email") or "").lower().strip() == e:
            return True
    return False


def mx_ok(domain):
    """A message is only worth writing if the domain can receive mail."""
    try:
        out = subprocess.run(["dig", "+short", "MX", domain], capture_output=True,
                             text=True, timeout=20).stdout.strip()
        if out:
            return True
        a = subprocess.run(["dig", "+short", "A", domain], capture_output=True,
                           text=True, timeout=20).stdout.strip()
        return bool(a)
    except Exception:
        return False


def main():
    do_send = "--send" in sys.argv
    ledger = load_sent()
    sent = 0
    for t in TARGETS:
        if sent >= CAP:
            print("cap reached, stopping")
            break
        if already_sent(ledger, t["email"]):
            print(f"SKIP (already in ledger): {t['email']}")
            continue
        if not mx_ok(t["site"]):
            print(f"SKIP (no MX/A for {t['site']}): {t['email']}")
            continue
        print(f"--- {t['email']} ({t['company']})")
        print(f"    why: {t['why']}")
        print(f"    subject: {t['subject']}")
        if not do_send:
            print("    [dry-run] not sending")
            continue
        res = mail_client.send_email(t["email"], t["subject"], t["body"],
                                     sender_name="Swarna Sekhar Dhar")
        print("    result:", json.dumps(res)[:200])
        if str(res.get("status")) == "success":
            sent += 1
            ledger["sent"].append({
                "email": t["email"],
                "company": t["company"],
                "sent_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "subject": t["subject"],
                "body": t["body"],
                "channel": "live-pain rescue (Freelancer public API -> named site contact)",
                "why": t["why"],
                "follow_up_due": True,
            })
            with open(LEDGER, "w") as f:
                json.dump(ledger, f, indent=1)
    print(f"\nsent {sent}")


if __name__ == "__main__":
    main()
