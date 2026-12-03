#!/usr/bin/env python3
"""Passive site & email-deliverability diagnostic (stdlib only).

Why this exists: cold "we have backend capacity" email produced 47 sends / 0
replies, and a scan of the 40 contacted domains showed 35 were completely healthy
-- we were pitching problems the recipients did not have. The lesson is that
relevance, not volume, moves a cold reply: a specific, verifiable observation about
the recipient's OWN domain. This tool produces that observation.

Email authentication is the sharper target than uptime: an agency or SaaS that
sends invoices, lead-gen campaigns or password resets loses money when its domain
lacks SPF/DKIM/DMARC enforcement, and most small firms do.

Checks (all passive -- one public GET and public DNS only, nothing fuzzed):
  * MX presence, RFC 7505 "null MX" (domain publishes that it refuses all mail)
  * SPF: present? multiple records? enforced (-all) or soft (~all)?
  * DMARC: missing / p=none (monitor only) / quarantine / reject
  * DKIM: probes common selectors for a published key
  * HTTPS reachability, certificate validity + expiry, http->https redirect

Usage:
    python3 site_scan.py --domains domains.txt --out reports/
    python3 site_scan.py --domain example.com
"""
from __future__ import annotations

import argparse
import concurrent.futures as futures
import datetime as dt
import json
import os
import re
import socket
import ssl
import struct
import sys
import urllib.error
import urllib.request

UA = "Mozilla/5.0 (X11; Linux aarch64) SiteIntegrityReport/1.0"
TIMEOUT = 12
DKIM_SELECTORS = ("default", "google", "selector1", "selector2", "mail", "dkim",
                  "s1", "s2", "k1", "resend", "sendgrid", "mandrill", "amazonses")


# ---------------------------------------------------------------- DNS
def _resolver() -> str:
    try:
        with open("/etc/resolv.conf") as fh:
            for line in fh:
                if line.startswith("nameserver"):
                    cand = line.split()[1]
                    if cand.count(".") == 3:
                        return cand
    except OSError:
        pass
    return "1.1.1.1"


QTYPES = {"A": 1, "AAAA": 28, "MX": 15, "NS": 2, "TXT": 16, "CNAME": 5}


def _dns_query(name: str, qtype: str) -> list[str]:
    """Minimal DNS query, so the tool needs no dnspython. Returns rdata strings."""
    import random

    if qtype not in QTYPES:
        raise ValueError(qtype)

    tid = random.randint(0, 0xFFFF)
    header = struct.pack(">HHHHHH", tid, 0x0100, 1, 0, 0, 0)
    q = b"".join(bytes([len(p)]) + p.encode() for p in name.split(".") if p) + b"\x00"
    packet = header + q + struct.pack(">HH", QTYPES[qtype], 1)

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(6)
    try:
        sock.sendto(packet, (_resolver(), 53))
        data, _ = sock.recvfrom(4096)
    finally:
        sock.close()

    ancount = struct.unpack(">H", data[6:8])[0]
    if ancount == 0:
        return []

    i = 12
    while i < len(data) and data[i] != 0:
        if data[i] & 0xC0 == 0xC0:
            i += 1
            break
        i += data[i] + 1
    i += 1 + 4

    out: list[str] = []
    for _ in range(ancount):
        if i + 10 >= len(data):
            break
        if data[i] & 0xC0 == 0xC0:
            i += 2
        else:
            while i < len(data) and data[i] != 0:
                i += data[i] + 1
            i += 1
        rtype, _rc, _ttl, rdlen = struct.unpack(">HHIH", data[i:i + 10])
        i += 10
        rd = data[i:i + rdlen]
        i += rdlen

        if rtype == 1 and rdlen == 4:
            out.append(".".join(str(b) for b in rd))
        elif rtype == 28 and rdlen == 16:
            out.append(socket.inet_ntop(socket.AF_INET6, rd))
        elif rtype in (15, 2):
            j, labels = (2 if rtype == 15 else 0), []
            pref = struct.unpack(">H", rd[:2])[0] if rtype == 15 else 0
            while j < len(rd) and rd[j] != 0:
                n = rd[j]
                labels.append(rd[j + 1:j + 1 + n].decode("ascii", "replace"))
                j += n + 1
            target = ".".join(labels)
            out.append(f"{pref} {target}" if rtype == 15 else target)
        elif rtype == 16:
            # One or more <len><bytes> character-strings, concatenated.
            j, chunks = 0, []
            while j < len(rd):
                n = rd[j]
                chunks.append(rd[j + 1:j + 1 + n].decode("utf-8", "replace"))
                j += n + 1
            out.append("".join(chunks))
    return out


def _txt(name: str) -> list[str]:
    try:
        return [t for t in _dns_query(name, "TXT") if t]
    except Exception:  # noqa: BLE001
        return []


def email_auth_report(domain: str) -> dict:
    """SPF / DMARC / DKIM posture. This is what actually costs a sender money."""
    rep: dict = {"spf": None, "spf_enforced": None, "spf_multiple": False,
                 "dmarc": None, "dmarc_policy": None, "dkim_selectors": []}

    spf_records = [t for t in _txt(domain) if t.lower().startswith("v=spf1")]
    rep["spf_multiple"] = len(spf_records) > 1
    if spf_records:
        rep["spf"] = spf_records[0]
        low = spf_records[0].lower()
        rep["spf_enforced"] = "-all" in low

    dmarc = [t for t in _txt(f"_dmarc.{domain}") if t.lower().startswith("v=dmarc1")]
    if dmarc:
        rep["dmarc"] = dmarc[0]
        m = re.search(r"\bp\s*=\s*(none|quarantine|reject)", dmarc[0], re.I)
        rep["dmarc_policy"] = m.group(1).lower() if m else None

    for sel in DKIM_SELECTORS:
        recs = _txt(f"{sel}._domainkey.{domain}")
        if any("v=dkim1" in r.lower() or "p=" in r.lower() for r in recs):
            rep["dkim_selectors"].append(sel)
    return rep


# ---------------------------------------------------------------- HTTP / TLS
def http_report(domain: str) -> dict:
    rep: dict = {"url": None, "status": None, "tls_ok": None, "cert_days_left": None,
                 "cert_cn": None, "http_redirect": None, "title": None,
                 "server": None, "errors": []}
    for scheme in ("https", "http"):
        url = f"{scheme}://{domain}/"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            ctx = ssl.create_default_context()
            with urllib.request.urlopen(req, timeout=TIMEOUT, context=ctx) as resp:
                body = resp.read(65536).decode("utf-8", "replace")
                rep.update(url=resp.geturl(), status=resp.status,
                           server=(resp.headers.get("Server") or "")[:40])
                m = re.search(r"<title[^>]*>(.*?)</title>", body, re.I | re.S)
                if m:
                    rep["title"] = re.sub(r"\s+", " ", m.group(1)).strip()[:90]
                if scheme == "http":
                    rep["http_redirect"] = str(resp.geturl()).startswith("https")
                else:
                    rep["tls_ok"] = True
                break
        except urllib.error.HTTPError as exc:
            rep["status"] = exc.code
            rep["url"] = url
            break
        except ssl.SSLCertVerificationError as exc:
            rep["tls_ok"] = False
            rep["errors"].append(f"TLS: {getattr(exc, 'verify_message', None) or exc.reason}")
            continue
        except Exception as exc:  # noqa: BLE001
            rep["errors"].append(f"{scheme}: {type(exc).__name__}")
            continue

    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((domain, 443), timeout=TIMEOUT) as raw:
            with ctx.wrap_socket(raw, server_hostname=domain) as tls:
                cert = tls.getpeercert() or {}
                not_after = cert.get("notAfter")
                if isinstance(not_after, str):
                    exp = dt.datetime.strptime(not_after, "%b %d %H:%M:%S %Y %Z")
                    rep["cert_days_left"] = (exp - dt.datetime.utcnow()).days
                for rdn in cert.get("subject", ()):  # type: ignore[union-attr]
                    for key, val in rdn:  # type: ignore[union-attr]
                        if key == "commonName":
                            rep["cert_cn"] = val
    except Exception as exc:  # noqa: BLE001
        rep["errors"].append(f"cert: {type(exc).__name__}")
    return rep


def scan(domain: str) -> dict:
    dns = {"a": [], "mx": [], "ns": [], "errors": [], "null_mx": False}
    for qtype, key in (("A", "a"), ("MX", "mx"), ("NS", "ns")):
        try:
            dns[key] = _dns_query(domain, qtype)
        except Exception as exc:  # noqa: BLE001
            dns["errors"].append(f"{qtype}: {type(exc).__name__}")

    dns["null_mx"] = any(
        len(m.strip().split()) >= 2 and m.strip().split()[0] == "0" and m.strip().split()[1] == "."
        for m in dns["mx"])

    auth = email_auth_report(domain)
    web = http_report(domain)

    findings: list[str] = []
    if dns["null_mx"]:
        findings.append("null MX (RFC 7505): domain refuses ALL email")
    elif not dns["mx"]:
        findings.append("no MX record: cannot receive email")
    if not dns["a"]:
        findings.append("no A record at apex")
    if web.get("tls_ok") is False:
        findings.append("HTTPS certificate fails validation")
    days = web.get("cert_days_left")
    if isinstance(days, int) and days < 15:
        findings.append(f"TLS certificate expires in {days} days")
    if "https:" in str(web.get("url")) and web.get("http_redirect") is False:
        findings.append("http:// does not redirect to https")
    status = web.get("status")
    if isinstance(status, int) and status >= 500:
        findings.append(f"homepage returns {status}")
    if status is None:
        findings.append("homepage unreachable")

    # Email authentication -- the revenue-relevant layer for senders.
    if auth["spf"] is None:
        findings.append("no SPF record: mail can be spoofed in the sender's name")
    elif auth["spf_multiple"]:
        findings.append("multiple SPF records: receivers treat as none (permerror)")
    elif auth["spf_enforced"] is False:
        findings.append("SPF ends in ~all (softfail), not -all (enforced)")
    if auth["dmarc"] is None:
        findings.append("no DMARC record: no policy, no reporting, weak deliverability")
    elif auth["dmarc_policy"] == "none":
        findings.append("DMARC p=none only: reporting without enforcement")
    if not auth["dkim_selectors"]:
        findings.append("no DKIM key on any probed selector")

    return {"domain": domain, "dns": dns, "auth": auth, "web": web,
            "findings": findings, "signal": len(findings)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--domain", action="append", default=[])
    ap.add_argument("--domains", help="file, one domain per line")
    ap.add_argument("--out", default="reports")
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()

    domains = list(args.domain)
    if args.domains:
        with open(args.domains) as fh:
            domains += [ln.strip() for ln in fh if ln.strip() and not ln.startswith("#")]
    domains = sorted({d for d in domains if "." in d})
    if not domains:
        print("no domains given", file=sys.stderr)
        return 2

    results = []
    with futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        for res in pool.map(scan, domains):
            results.append(res)
            mark = "!!" if res["findings"] else "  "
            print(f"{mark} {res['domain']:<32} signal={res['signal']} "
                  f"{'; '.join(res['findings'])[:115]}")

    os.makedirs(args.out, exist_ok=True)
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    jpath = os.path.join(args.out, f"scan-{stamp}.json")
    with open(jpath, "w") as fh:
        json.dump({"scanned_at": stamp, "results": results}, fh, indent=1)

    md = os.path.join(args.out, f"scan-{stamp}.md")
    with open(md, "w") as fh:
        fh.write(f"# Site & email-deliverability scan {stamp}\n\n")
        fh.write(f"{len(results)} domains, "
                 f"{sum(1 for r in results if r['findings'])} with findings\n\n")
        for r in sorted(results, key=lambda x: -x["signal"]):
            fh.write(f"## {r['domain']}  (signal {r['signal']})\n")
            fh.write(f"- A: {', '.join(r['dns']['a']) or '-'}\n")
            fh.write(f"- MX: {', '.join(r['dns']['mx']) or '-'}\n")
            fh.write(f"- SPF: {r['auth']['spf'] or '-'}\n")
            fh.write(f"- DMARC: {r['auth']['dmarc'] or '-'}\n")
            fh.write(f"- DKIM selectors: {', '.join(r['auth']['dkim_selectors']) or '-'}\n")
            fh.write(f"- HTTP {r['web'].get('status')} {r['web'].get('url')}\n")
            fh.write(f"- cert days left: {r['web'].get('cert_days_left')}\n")
            if r["findings"]:
                fh.write("- findings:\n")
                for f in r["findings"]:
                    fh.write(f"  - {f}\n")
            fh.write("\n")

    print(f"\njson: {jpath}\nmd:   {md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
