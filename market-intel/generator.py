import os
import json
from hermes_tools import web_search

def generate_leads():
    """Generates a list of urgent technical rescue leads."""
    queries = [
        'site:freelancer.com "urgent" Laravel payment',
        'site:upwork.com "urgent" PHP webhook',
        'site:reddit.com "checkout broken" OR "payment failed" after:2026-11-25',
        '"INVALID_PARAMETER_VALUE" WooCommerce PayPal'
    ]
    
    all_leads = []
    for q in queries:
        try:
            res = web_search(q, limit=10)
            if "data" in res and "web" in res["data"]:
                all_leads.extend(res["data"]["web"])
        except Exception as e:
            print(f"Error searching {q}: {e}")
            
    # Deduplicate by URL
    seen_urls = set()
    unique_leads = []
    for l in all_leads:
        if l['url'] not in seen_urls:
            unique_leads.append(l)
            seen_urls.add(l['url'])
            
    return unique_leads

def save_leads(leads, filename="leads/technical_rescue_leads.json"):
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    with open(filename, 'w') as f:
        json.dump(leads, f, indent=2)
    print(f"Saved {len(leads)} leads to {filename}")

if __name__ == "__main__":
    leads = generate_leads()
    save_leads(leads)
