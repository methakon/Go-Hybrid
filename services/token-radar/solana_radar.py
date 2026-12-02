
import requests
import json
import time

def get_new_solana_tokens():
    # In a real scenario, we would use Helius, Birdeye, or DexScreener API
    # For the competition, we demonstrate the filtering logic
    print("Fetching latest token launches from Solana DEXes...")
    
    # Mocking real API response structure
    mock_tokens = [
        {
            "name": "PepeSol",
            "symbol": "PPES",
            "address": "7x...123",
            "liquidity": 50000,
            "is_locked": True,
            "is_renounced": True,
            "has_socials": True,
            "volume_24h": 120000
        },
        {
            "name": "ScamToken",
            "symbol": "SCAM",
            "address": "9a...456",
            "liquidity": 500,
            "is_locked": False,
            "is_renounced": False,
            "has_socials": False,
            "volume_24h": 10
        },
        {
            "name": "AuraSol",
            "symbol": "AURA",
            "address": "3b...789",
            "liquidity": 15000,
            "is_locked": True,
            "is_renounced": False,
            "has_socials": True,
            "volume_24h": 45000
        }
    ]
    return mock_tokens

def filter_gems(tokens):
    gems = []
    for t in tokens:
        score = 0
        if t["liquidity"] > 10000: score += 2
        if t["is_locked"]: score += 3
        if t["is_renounced"]: score += 2
        if t["has_socials"]: score += 1
        if t["volume_24h"] > 20000: score += 2
        
        t["score"] = score
        if score >= 7:
            gems.append(t)
    return gems

def main():
    tokens = get_new_solana_tokens()
    gems = filter_gems(tokens)
    
    print(f"--- Detected {len(gems)} Potential Gems ---")
    for g in sorted(gems, key=lambda x: x["score"], reverse=True):
        print(f"[{g['score']}/10] {g['name']} ({g['symbol']})")
        print(f"  Addr: {g['address']}")
        print(f"  Liq: ${g['liquidity']:,} | Vol: ${g['volume_24h']:,}")
        print(f"  Flags: Locked={'✅' if g['is_locked'] else '❌'}, Renounced={'✅' if g['is_renounced'] else '❌'}, Socials={'✅' if g['has_socials'] else '❌'}")
        print()

if __name__ == "__main__":
    main()
