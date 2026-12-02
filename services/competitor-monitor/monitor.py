import requests
from bs4 import BeautifulSoup
import json
import os

def fetch_price(url, selector):
    try:
        resp = requests.get(url, timeout=10, headers={'User-Agent': 'Mozilla/5.0'})
        soup = BeautifulSoup(resp.text, 'html.parser')
        price_tag = soup.select_one(selector)
        if price_tag:
            return price_tag.get_text(strip=True)
        return "Not found"
    except Exception as e:
        return str(e)

if __name__ == "__main__":
    # Example: Monitor AWS vs Google Cloud vs Azure pricing (or just a few target SaaS)
    targets = [
        {"name": "Competitor A", "url": "https://example.com/pricing", "selector": ".price"},
    ]
    # In a real scenario, this would be customized for a client.
    print("Competitor Price Monitor Started")
