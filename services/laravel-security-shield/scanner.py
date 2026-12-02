import os
import json
import re

def check_laravel_version(lock_file):
    if not os.path.exists(lock_file):
        return "Unknown", "Missing composer.lock"
    
    with open(lock_file, 'r') as f:
        data = json.load(f)
        for package in data.get('packages', []):
            if package['name'] == 'laravel/framework':
                return package['version'], None
    return "Not found", "laravel/framework not in composer.lock"

def check_distinct_rule_usage(base_path):
    vulnerable_files = []
    # Search for validation rules containing 'distinct'
    for root, _, files in os.walk(base_path):
        for file in files:
            if file.endswith('.php'):
                path = os.path.join(root, file)
                try:
                    with open(path, 'r', errors='ignore') as f:
                        content = f.read()
                        if 'distinct' in content:
                            vulnerable_files.append(path)
                except:
                    continue
    return vulnerable_files

def run_audit(project_path):
    print(f"--- Laravel Security Shield Audit: {project_path} ---")
    
    # 1. Version Check
    version, err = check_laravel_version(os.path.join(project_path, 'composer.lock'))
    print(f"Laravel Version: {version}")
    
    # Dec 2 advisories fixed in 13.45.0 / 12.75.0
    vulnerable = False
    if version.startswith('v13.'):
        v_num = int(version.split('.')[1])
        if v_num < 45:
            vulnerable = True
    elif version.startswith('v12.'):
        v_num = int(version.split('.')[1])
        if v_num < 75:
            vulnerable = True
            
    if vulnerable:
        print("[!] CRITICAL: Your version is vulnerable to Dec 2 IP Spoofing and DoS advisories.")
    else:
        print("[+] Version is secure against Dec 2 advisories.")
        
    # 2. Distinct Rule Audit
    print("Scanning for 'distinct' validation rule usage...")
    files = check_distinct_rule_usage(project_path)
    if files:
        print(f"[!] Found {len(files)} files using 'distinct' rule. These need manual verification:")
        for f in files[:5]:
            print(f"  - {f}")
        if len(files) > 5:
            print(f"  ... and {len(files)-5} more.")
    else:
        print("[+] No usage of 'distinct' rule found.")

    # 3. Environment check
    env_path = os.path.join(project_path, '.env')
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            content = f.read()
            if 'APP_DEBUG=true' in content:
                print("[!] WARNING: APP_DEBUG is set to true in production.")
            else:
                print("[+] APP_DEBUG is false.")
    
    print("--- Audit Complete ---")

if __name__ == "__main__":
    # Test on current dir if it was a laravel project
    run_audit(".")
