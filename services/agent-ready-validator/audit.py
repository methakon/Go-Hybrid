import requests
import sys
from bs4 import BeautifulSoup
import json

def audit_site(url):
    results = {
        "url": url,
        "score": 0,
        "checks": []
    }
    
    headers = {"User-Agent": "Mozilla/5.0 (compatible; AgentReadyBot/1.0; +https://berhampore.in/agentic-ready)"}
    # 1. robots.txt
    try:
        r = requests.get(f"{url.rstrip('/')}/robots.txt", headers=headers, timeout=5)
        if r.status_code == 200:
            if "User-agent: *" in r.text and "Allow: /" in r.text:
                results["score"] += 20
                results["checks"].append({"name": "Agent-friendly robots.txt", "status": "PASS", "points": 20})
            else:
                results["checks"].append({"name": "Agent-friendly robots.txt", "status": "FAIL", "points": 0})
    except Exception as e:
        results["checks"].append({"name": "robots.txt accessibility", "status": f"ERROR: {str(e)}", "points": 0})

    # 2. OpenAPI / AI Plugin
    paths = ["/openapi.json", "/api-docs", "/.well-known/ai-plugin.json", "/swagger.json"]
    found_api = False
    for path in paths:
        try:
            r = requests.head(f"{url.rstrip('/')}{path}", headers=headers, timeout=3)
            if r.status_code == 200:
                results["score"] += 30
                results["checks"].append({"name": f"Discovery: {path}", "status": "PASS", "points": 30})
                found_api = True
                break
        except:
            continue
    if not found_api:
        results["checks"].append({"name": "Machine-readable API discovery", "status": "FAIL", "points": 0})

    # 3. HTML Semantics
    try:
        r = requests.get(url, headers=headers, timeout=5)
        soup = BeautifulSoup(r.text, 'html.parser')
        
        # Check for ARIA labels or data-testid
        if soup.find_all(attrs={"data-testid": True}) or soup.find_all(attrs={"aria-label": True}):
            results["score"] += 25
            results["checks"].append({"name": "Semantic tagging (data-testid/aria)", "status": "PASS", "points": 25})
        else:
            results["checks"].append({"name": "Semantic tagging", "status": "FAIL", "points": 0})
            
        # Check for JSON-LD
        if soup.find('script', type='application/ld+json'):
            results["score"] += 25
            results["checks"].append({"name": "Structured Data (JSON-LD)", "status": "PASS", "points": 25})
        else:
            results["checks"].append({"name": "Structured Data", "status": "FAIL", "points": 0})
    except:
        results["checks"].append({"name": "HTML Analysis", "status": "ERROR", "points": 0})

    return results

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 audit.py <url>")
        sys.exit(1)
    
    target = sys.argv[1]
    if not target.startswith("http"):
        target = "https://" + target
        
    audit_results = audit_site(target)
    print(json.dumps(audit_results, indent=2))
