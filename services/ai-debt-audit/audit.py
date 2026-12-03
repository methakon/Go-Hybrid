
import os
import re
import sys

def audit_code(content):
    issues = []
    # 1. Hardcoded Secrets (already in scanner, but good to include)
    if re.search(r'(api_key|secret|password)\s*=\s*["\'][a-zA-Z0-9]{16,}', content, re.I):
        issues.append("POSSIBLE_SECRET_LEAK")
    
    # 2. Vibe-coding artifacts: "TODO", "FIXME", "REPLACE_ME", "I don't know"
    if re.search(r'REPLACE_ME|YOUR_API_KEY|INSERT_LOGIC_HERE', content):
        issues.append("AI_PLACEHOLDER_DETECTED")
    
    # 3. Missing Error Handling (bare except)
    if re.search(r'except:\s*pass', content) or re.search(r'catch\s*\(e\)\s*\{\}', content):
        issues.append("EMPTY_ERROR_CATCH")
    
    # 4. Long functions (typical of one-shot generation)
    if content.count('\n') > 200:
        issues.append("SMELL_LONG_FUNCTION")
        
    return issues

def main(target_dir):
    report = {}
    for root, _, files in os.walk(target_dir):
        for f in files:
            if f.endswith(('.py', '.js', '.ts')):
                path = os.path.join(root, f)
                with open(path, 'r', errors='ignore') as f_in:
                    content = f_in.read()
                    issues = audit_code(content)
                    if issues:
                        report[path] = issues
    
    for path, issues in report.items():
        print(f"{path}: {', '.join(issues)}")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
