#!/usr/bin/env python3
"""Verified-rail bounty radar.

Discipline (from git-bounties-earnings §6): a watchdog that has never produced a
result is BROKEN, not conservative. This one therefore:
  * probes every source by hand-equivalent call (no parser guessing),
  * gates alerts on a monetary signal ($ or USDC amount),
  * prints COVERAGE + a per-source status word so silence is auditable,
  * exits non-zero if every source failed (a permanent layout change, not "quiet").

Sources are only added after a manual probe returned >=1 concrete item.
"""
from __future__ import annotations

import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "radar_last.json")
UA = {"user-agent": "Mozilla/5.0 (X11; Linux aarch64) radar/1.0"}


def get(url: str, timeout: int = 30, headers: dict | None = None) -> str:
    h = dict(UA)
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def get_json(url: str, timeout: int = 30):
    return json.loads(get(url, timeout))


# ---------------------------------------------------------------- sources

def src_superteam(state: dict) -> list[dict]:
    """Superteam Earn — verified live 2026-11-30 (10 open listings)."""
    d = get_json("https://superteam.fun/api/listings?take=100&status=open")
    items = d if isinstance(d, list) else (d.get("listings") or d.get("data") or [])
    if not items:
        raise RuntimeError("returned 0 listings (layout change?)")
    out = []
    now = datetime.now(timezone.utc)
    for x in items:
        dl = str(x.get("deadline") or "")[:10]
        amt = x.get("rewardAmount")
        if not dl or amt is None:
            continue
        try:
            dl_date = datetime.fromisoformat(dl).replace(tzinfo=timezone.utc)
        except ValueError:
            continue
        out.append({
            "source": "superteam",
            "id": x.get("slug"),
            "title": (x.get("title") or "")[:120],
            "deadline": dl,
            "amount": amt,
            "url": f"https://earn.superteam.fun/listing/{x.get('slug')}",
            "days_left": (dl_date - now).days,
        })
    state["superteam_total"] = len(out)
    return out


def src_opire(state: dict) -> list[dict]:
    """Opire — expected to be near-dead; report the count, alert nothing."""
    d = get_json("https://api.opire.dev/rewards?status=OPEN&limit=100")
    items = d if isinstance(d, list) else d.get("items") or []
    state["opire_total"] = len(items)
    out = []
    for r in items:
        price = (r.get("pendingPrice") or {}).get("value", 0) / 100.0
        if price < 20:
            continue
        out.append({
            "source": "opire",
            "id": r.get("id"),
            "title": (r.get("title") or "")[:120],
            "deadline": "",
            "amount": round(price, 2),
            "url": r.get("url"),
            "days_left": None,
        })
    return out


def src_algora_claims(state: dict) -> list[dict]:
    """GitHub search for live Algora claims (the only live Algora discovery path)."""
    # Uses gh when available; unauthenticated search is rate-limited, so failures
    # are reported rather than raised.
    import subprocess
    q = 'is:issue is:open algora in:comments sort:created-desc'
    try:
        raw = subprocess.run(
            ["gh", "api", f"search/issues?q={urllib.parse.quote(q)}&per_page=30",
             "--jq", ".total_count"],
            capture_output=True, text=True, timeout=60,
        )
        if raw.returncode != 0:
            raise RuntimeError((raw.stderr or "").strip()[:200] or "gh failed")
        state["algora_claims_total"] = int((raw.stdout or "0").strip() or 0)
        return []  # amounts are not published on issues; nothing to alert on
    except Exception as e:  # noqa: BLE001
        raise RuntimeError(f"gh search failed: {e}")


def src_makefun(state: dict) -> list[dict]:
    """make.fun — verified live 2026-12-03."""
    d = get_json("https://make.fun/api/competitions?status=open")
    items = d if isinstance(d, list) else d.get("items") or []
    state["makefun_total"] = len(items)
    out = []
    now = datetime.now(timezone.utc)
    for x in items:
        amt = x.get("rewardAmount")
        dl = x.get("deadline")
        if not dl or amt is None:
            continue
        try:
            dl_date = datetime.fromisoformat(dl.replace("Z", "+00:00")).replace(tzinfo=timezone.utc)
        except ValueError:
            continue
        out.append({
            "source": "make.fun",
            "id": x.get("id"),
            "title": (x.get("title") or "")[:120],
            "deadline": dl[:10],
            "amount": amt,
            "url": f"https://make.fun/competition/{x.get('id')}",
            "days_left": (dl_date - now).days,
        })
    return out


# ------------------------------------------------- the money gate

MONEY = re.compile(r"(\$\s?[\d,]+(?:\.\d+)?)|(\b[\d,]+\s?(?:USDC|USD|eur|EUR)\b)")


def gate(candidates: list[dict]) -> list[dict]:
    """Keep only items with a real monetary amount and a future deadline."""
    keep = []
    for c in candidates:
        if not c.get("amount") or c["amount"] <= 0:
            continue
        d = c.get("days_left")
        if d is not None and d <= 0:
            continue
        keep.append(c)
    keep.sort(key=lambda c: (c.get("days_left") if c.get("days_left") is not None else 9999,
                             -float(c["amount"])))
    return keep


def main() -> int:
    state: dict = {"ran_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    status: dict[str, str] = {}
    cands: list[dict] = []

    for name, fn in (("superteam", src_superteam), ("opire", src_opire),
                     ("algora", src_algora_claims), ("make.fun", src_makefun)):
        try:
            cands += fn(state)
            status[name] = "ok"
        except Exception as e:  # noqa: BLE001
            status[name] = f"FAILED: {e}"

    live = gate(cands)
    state["status"] = status
    state["actionable"] = live
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=1)

    print("=== RADAR", state["ran_at"], "===")
    print("coverage:", json.dumps(status, indent=1))
    print("raw counts:", {k: v for k, v in state.items()
                          if k.endswith(("_total", "claims_total"))})
    if live:
        print(f"\n{len(live)} actionable item(s):")
        for c in live[:25]:
            dl = f"{c['days_left']}d" if c.get("days_left") is not None else "open"
            print(f"  [{c['source']}] ${c['amount']:>8} | {dl:>5} | {c['title'][:66]}")
    else:
        print("\nNOTHING FUNDED. This is a real finding, not a silent tick.")

    failed = [k for k, v in status.items() if v.startswith("FAILED")]
    if len(failed) == len(status):
        print("\nALL SOURCES FAILED — treat as permanent layout change, re-probe by hand.")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
