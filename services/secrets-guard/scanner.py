
import os
import re
import json

# Common secret patterns
PATTERNS = {
    "Generic API Key": r'(?i)(api[_-]?key|access[_-]?token|secret|password|passwd|auth)[\s:=]+["\']([a-zA-Z0-9_\-]{16,})["\']',
    "Slack Webhook": r'https://hooks.slack.com/services/T[A-Z0-9]+/B[A-Z0-9]+/[A-Za-z0-9]+',
    "AWS Access Key": r'AKIA[0-9A-Z]{16}',
    "GitHub Token": r'gh[opst]_[a-zA-Z0-9]{36,}'
}

def scan_file(path):
    issues = []
    with open(path, 'r', errors='ignore') as f:
        content = f.read()
        for name, pattern in PATTERNS.items():
            matches = re.finditer(pattern, content)
            for m in matches:
                issues.append({
                    "type": name,
                    "match": m.group(0),
                    "line": content.count('\n', 0, m.start()) + 1
                })
    return issues

def main():
    report = []
    for root, _, files in os.walk('.'):
        if any(x in root for x in ['.git', 'node_modules', '.hermes']):
            continue
        for f in files:
            if f.endswith(('.py', '.js', '.env', '.sh', '.yml', '.yaml')):
                path = os.path.join(root, f)
                issues = scan_file(path)
                if issues:
                    report.append({"file": path, "issues": issues})
    
    with open('secrets_report.json', 'w') as f:
        json.dump(report, f, indent=2)
    
    print(f"Scan complete. Found {len(report)} files with issues.")
    if report:
        print("Check secrets_report.json for details.")

if __name__ == "__main__":
    main()
