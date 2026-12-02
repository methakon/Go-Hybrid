import os
import re

def scan_file(path):
    issues = []
    with open(path, 'r', errors='ignore') as f:
        content = f.read()
        
        # 1. Backdoors / Obfuscation
        if 'eval(base64_decode' in content:
            issues.append("Suspicious obfuscation: eval(base64_decode(...))")
        if 'shell_exec' in content:
            issues.append("Potential shell execution: shell_exec")
        
        # 2. Hardcoded Secrets
        if re.search(r'API_KEY\s*=\s*["'][a-zA-Z0-9_-]{20,}["']', content):
            issues.append("Potential hardcoded API Key")
            
        # 3. Deprecated PHP
        if 'mysql_connect' in content:
            issues.append("Deprecated: mysql_connect (PHP < 7.0)")
            
    return issues

def scan_directory(directory):
    results = {}
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.endswith('.php'):
                path = os.path.join(root, file)
                issues = scan_file(path)
                if issues:
                    results[path] = issues
    return results

if __name__ == "__main__":
    import sys
    target = sys.argv[1] if len(sys.argv) > 1 else "."
    print(f"Scanning {target} for CodeCanyon integrity issues...")
    results = scan_directory(target)
    for path, issues in results.items():
        print(f"[{path}]")
        for issue in issues:
            print(f" - {issue}")