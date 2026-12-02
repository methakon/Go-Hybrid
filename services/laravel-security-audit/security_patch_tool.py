import sys
import os

def check_vulnerability(path):
    print(f"Scanning {path} for Laravel CVE-2026-114509 (TokenGuard Array Injection)...")
    findings = []
    
    # Look for TokenGuard usage or custom auth providers
    for root, dirs, files in os.walk(path):
        for file in files:
            if file.endswith('.php'):
                file_path = os.path.join(root, file)
                with open(file_path, 'r', errors='ignore') as f:
                    content = f.read()
                    if 'TokenGuard' in content or 'api_token' in content:
                        findings.append(f"Potential TokenGuard vulnerability in {file_path}")
    
    print(f"Scanning {path} for Laravel CVE-2026-114508 (JSON:API Truncate Leak)...")
    for root, dirs, files in os.walk(path):
        for file in files:
            if 'Resource' in file and file.endswith('.php'):
                file_path = os.path.join(root, file)
                with open(file_path, 'r', errors='ignore') as f:
                    content = f.read()
                    if 'JsonApi' in content or 'include' in content:
                        findings.append(f"Potential JSON:API Truncate vulnerability in {file_path}")
                        
    return findings

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 security_patch_tool.py <path_to_laravel_project>")
    else:
        res = check_vulnerability(sys.argv[1])
        for r in res:
            print(r)