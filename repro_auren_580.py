
import sys
import os

# Add AUREN to path
sys.path.append(os.path.join(os.getcwd(), "bounties/AUREN"))

def test_rounding():
    # Mock data based on issue #580
    balances = {
        "0x123": 0.00000040, # cbBTC
        "0x456": 0.04         # USDC
    }
    by_addr = {
        "0x123": {"symbol": "cbBTC", "ticker": "cbBTC-USD", "multiplier": 1.0},
        "0x456": {"symbol": "USDC", "ticker": "USDC-USD", "multiplier": 1.0}
    }
    live_prices = {
        "cbBTC-USD": 100000.0,
        "USDC-USD": 1.0
    }
    supported = ["cbBTC-USD", "USDC-USD"]

    # Inline the logic from wallet.py (simplified)
    rows = []
    for addr, amount in balances.items():
        t = by_addr.get(addr)
        symbol = t.get("symbol")
        ticker = t.get("ticker")
        price = live_prices.get(ticker)
        multiplier = t.get("multiplier")
        
        # UPDATED LOGIC with rounding to 10
        shares = round(amount * multiplier, 10)
        value = round(shares * price, 2)
        
        rows.append({
            "token": symbol,
            "shares": shares,
            "value": value,
            "supported": True
        })

    print("Rows (Original Logic):")
    for r in rows:
        print(r)

    # Check weights
    total = sum(r["value"] for r in rows if r["supported"])
    print(f"Total Value: {total}")
    if total > 0:
        for r in rows:
            weight = (r["value"] / total) * 100
            print(f"Token: {r['token']}, Weight: {weight}%")

if __name__ == "__main__":
    test_rounding()
