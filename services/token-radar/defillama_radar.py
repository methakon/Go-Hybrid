import requests
import json

def get_defillama_protocols():
    url = "https://api.llama.fi/protocols"
    response = requests.get(url)
    if response.status_code == 200:
        return response.json()
    return []

def analyze_tokenless(protocols):
    tokenless = []
    for p in protocols:
        if not p.get('tokenSymbol'):
            tvl = p.get('tvl')
            if tvl is not None and tvl > 1000000:
                tokenless.append({
                    "name": p['name'],
                    "category": p.get('category'),
                    "tvl": tvl,
                    "chain": p.get('chain'),
                    "url": p.get('url'),
                    "description": p.get('description', '')
                })
    return tokenless

def rank_protocols(protocols):
    return sorted(protocols, key=lambda x: x['tvl'], reverse=True)

if __name__ == "__main__":
    print("Fetching DefiLlama protocols...")
    protocols = get_defillama_protocols()
    print(f"Total protocols: {len(protocols)}")
    
    tokenless = analyze_tokenless(protocols)
    print(f"Tokenless protocols with >$1M TVL: {len(tokenless)}")
    
    ranked = rank_protocols(tokenless)
    print("\n--- Top 10 Tokenless Protocols (by TVL) ---")
    for i, p in enumerate(ranked[:10]):
        print(f"{i+1}. {p['name']} ({p['category']}) - TVL: ${p['tvl']:,.2f}")
        print(f"   URL: {p['url']}")
        print()