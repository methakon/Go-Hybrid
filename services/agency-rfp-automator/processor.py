import sys
import json
import os
import requests

def parse_rfp(text):
    # Use the local DeepSeek-R1-32B at port 8001 (OpenAI compatible)
    url = "http://127.0.0.1:8001/v1/chat/completions"
    prompt = f"Extract key technical requirements, budget, timeline, and tech stack from this RFP text. Return valid JSON only with keys: technical_requirements (list), budget, timeline, tech_stack (list).\n\nRFP TEXT:\n{text}"
    
    try:
        resp = requests.post(url, json={
            "model": "deepseek-r1-32b",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.1
        }, timeout=60)
        content = resp.json()['choices'][0]['message']['content']
        # Clean up code blocks if any
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0]
        elif "```" in content:
            content = content.split("```")[1].split("```")[0]
        return json.loads(content.strip())
    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 processor.py <rfp_text_file>")
        sys.exit(1)
    
    with open(sys.argv[1], 'r') as f:
        data = f.read()
    
    result = parse_rfp(data)
    print(json.dumps(result, indent=2))
