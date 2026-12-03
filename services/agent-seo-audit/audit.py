import sys
import os
import subprocess
import json
import re

def get_page_content(url):
    try:
        # Use curl to get the page, then pipe to a simple text extractor
        # Since Chromium is broken, we use raw text extraction from HTML
        result = subprocess.run(['curl', '-sL', url], capture_output=True, text=True, timeout=15)
        if result.returncode != 0:
            return None
        
        # Simple HTML tag removal
        text = re.sub('<[^>]+>', ' ', result.stdout)
        text = ' '.join(text.split())
        return text[:4000] # Cap for LLM context
    except Exception as e:
        print(f"Error fetching {url}: {e}")
        return None

def analyze_with_llm(content):
    # Call the local memory gateway to get an analysis from Qwen/DeepSeek
    # This simulates how an agent 'sees' the page.
    prompt = f"""
Analyze the following website content from the perspective of an AI Agent (like a shopping assistant or a technical integration agent).
Assess:
1. **Indexability:** How easy is it to find the primary value proposition?
2. **Actionability:** Are there clear links, buttons, or API descriptions that an agent can understand?
3. **Agent-Friction:** Are there popups, complex layouts, or vague language that would confuse an agent?
4. **Scoring:** Give a score out of 100 for 'Agent-Friendliness'.

Content:
{content}

Respond in clean JSON format.
"""
    
    try:
        import requests
        # Port 8080 is the memory gateway
        response = requests.post("http://127.0.0.1:8080/v1/chat/completions", json={
            "model": "qwen14b-mysql-brain",
            "messages": [{"role": "user", "content": prompt}]
        }, timeout=30)
        
        res_json = response.json()
        return res_json['choices'][0]['message']['content']
    except Exception as e:
        return json.dumps({"error": str(e)})

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 audit.py <url>")
        sys.exit(1)
    
    url = sys.argv[1]
    print(f"Auditing {url} for Agent-SEO...")
    content = get_page_content(url)
    if content:
        analysis = analyze_with_llm(content)
        print("\n=== Agent-SEO Audit Report ===")
        print(analysis)
    else:
        print("Failed to retrieve content.")
