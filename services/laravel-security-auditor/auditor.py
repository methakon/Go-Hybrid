import sys
import json
import subprocess
import os

def audit_laravel(composer_lock_path):
    if not os.path.exists(composer_lock_path):
        return {"error": "composer.lock not found"}
    
    try:
        # Run composer audit if installed
        result = subprocess.run(["composer", "audit", "--format=json", "--locked"], capture_output=True, text=True)
        if result.returncode == 0 or result.returncode == 1: # 1 means vulnerabilities found
            return json.loads(result.stdout)
        else:
            return {"error": "composer audit failed", "stderr": result.stderr}
    except FileNotFoundError:
        return {"error": "composer command not found"}

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(json.dumps({"error": "Usage: python auditor.py <path_to_composer_lock>"}))
        sys.exit(1)
    
    path = sys.argv[1]
    print(json.dumps(audit_laravel(path), indent=2))
