import sys
import requests
from bs4 import BeautifulSoup
import json

def audit_site(url):
    results = {
        "url": url,
        "robots_txt": "Missing",
        "agent_friendly_robots": False,
        "structured_data_count": 0,
        "semantic_score": 0,
        "ai_directives": [],
        "agent_json": "Missing",
        "status": "PASS"
    }
    
    # 1. Robots.txt
    robots_url = f"{url.rstrip('/')}/robots.txt"
    try:
        resp = requests.get(robots_url, timeout=10)
        if resp.status_code == 200:
            results["robots_txt"] = "Found"
            content = resp.text.lower()
            agent_keywords = ["gptbot", "ccbot", "anthropic", "google-extended", "claudebot"]
            if any(k in content for k in agent_keywords):
                results["agent_friendly_robots"] = True
    except:
        pass
        
    # 2. .well-known/ai-agents.json (Proposed)
    agent_json_url = f"{url.rstrip('/')}/.well-known/ai-agents.json"
    try:
        resp = requests.get(agent_json_url, timeout=10)
        if resp.status_code == 200:
            results["agent_json"] = "Found"
    except:
        pass

    # 3. HTML Analysis
    try:
        resp = requests.get(url, timeout=15, headers={"User-Agent": "Hermes-Agent-Compliance-Auditor/1.0"})
        soup = BeautifulSoup(resp.text, 'html.parser')
        
        # Semantic elements
        semantic_tags = ['header', 'footer', 'main', 'article', 'section', 'nav', 'aside']
        found_semantics = [tag for tag in semantic_tags if soup.find(tag)]
        results["semantic_score"] = len(found_semantics)
        
        # Meta tags for AI
        meta_tags = soup.find_all('meta')
        for tag in meta_tags:
            name = tag.get('name', '').lower()
            property = tag.get('property', '').lower()
            if 'ai' in name or 'bot' in name or 'ai' in property:
                results["ai_directives"].append({"name": name or property, "content": tag.get('content')})
                
        # Structured Data
        scripts = soup.find_all('script', type='application/ld+json')
        results["structured_data_count"] = len(scripts)
        
        # Final status check
        if results["semantic_score"] < 3 or results["structured_data_count"] == 0:
            results["status"] = "IMPROVABLE"
        if results["robots_txt"] == "Missing":
            results["status"] = "FAIL"
            
    except Exception as e:
        results["error"] = str(e)
        results["status"] = "ERROR"
        
    return results

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 audit.py <url>")
        sys.exit(1)
    
    target_url = sys.argv[1]
    if not target_url.startswith('http'):
        target_url = 'https://' + target_url
        
    report = audit_site(target_url)
    print(json.dumps(report, indent=2))
