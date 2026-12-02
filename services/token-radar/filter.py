
import json

def is_likely_tokenless(protocol):
    # Blacklist categories
    blacklist_categories = ['CEX', 'Bridge', 'Liquid Staking', 'Wrapped Tokens', 'Staked ETH']
    if protocol.get('category') in blacklist_categories:
        return False
        
    # Check for existing tokens
    if protocol.get('gecko_id') or protocol.get('token'):
        return False
        
    # Filter by name/slug for 'V3', 'V2' if they belong to a parent with a token
    name = protocol.get('name', '').lower()
    if any(x in name for x in [' v2', ' v3', ' staked', ' wrapped']):
        return False
        
    return True

if __name__ == "__main__":
    try:
        with open('protocols_sample.json', 'r') as f:
            protocols = json.load(f)
            
        tokenless = [p for p in protocols if is_likely_tokenless(p)]
        tokenless_sorted = sorted(tokenless, key=lambda x: x.get('tvl') if x.get('tvl') is not None else 0, reverse=True)
        
        print(f"Filtered Tokenless Protocols: {len(tokenless_sorted)}")
        for p in tokenless_sorted[:10]:
            print(f"- {p['name']} (TVL: ${p.get('tvl', 0):,.2f}) - {p.get('category')}")
    except FileNotFoundError:
        print("protocols_sample.json not found. Run the fetch script first.")
