import sys
import json
import subprocess
import os
import re

class LaravelAuditor:
    def __init__(self, project_path):
        self.project_path = project_path
        self.issues = []

    def scan(self):
        composer_lock = os.path.join(self.project_path, 'composer.lock')
        
        # 1. Official Composer Audit
        composer_audit = self.run_composer_audit(composer_lock)
        if 'error' not in composer_audit:
            self.issues.append({'type': 'composer_audit', 'data': composer_audit})
        
        # 2. Static Security Checks
        self.check_debug_mode()
        self.check_app_key()
        self.check_env_exposure()
        
        return self.issues

    def run_composer_audit(self, composer_lock_path):
        if not os.path.exists(composer_lock_path):
            return {"error": "composer.lock not found"}
        
        try:
            result = subprocess.run(["composer", "audit", "--format=json", "--locked"], capture_output=True, text=True)
            if result.returncode in [0, 1]:
                return json.loads(result.stdout)
            return {"error": "composer audit failed", "stderr": result.stderr}
        except FileNotFoundError:
            return {"error": "composer not found"}

    def check_debug_mode(self):
        env_path = os.path.join(self.project_path, '.env')
        if os.path.exists(env_path):
            with open(env_path, 'r') as f:
                if 'APP_DEBUG=true' in f.read():
                    self.issues.append({
                        'severity': 'HIGH',
                        'title': 'Debug Mode Enabled',
                        'description': 'APP_DEBUG is set to true in .env. This leaks detailed error stack traces to users.'
                    })

    def check_app_key(self):
        env_path = os.path.join(self.project_path, '.env')
        if os.path.exists(env_path):
            with open(env_path, 'r') as f:
                content = f.read()
                if 'APP_KEY=' not in content or 'APP_KEY=base64:' not in content:
                    self.issues.append({
                        'severity': 'CRITICAL',
                        'title': 'Invalid APP_KEY',
                        'description': 'The application key is missing or incorrectly formatted, breaking encryption and session security.'
                    })

    def check_env_exposure(self):
        # Heuristic: check if public/.env exists (common misconfiguration)
        public_env = os.path.join(self.project_path, 'public', '.env')
        if os.path.exists(public_env):
            self.issues.append({
                'severity': 'CRITICAL',
                'title': '.env File Exposed in Public Directory',
                'description': 'The .env file is present in the public web root and likely accessible to the world.'
            })

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(json.dumps({"error": "Usage: python auditor.py <project_path>"}))
        sys.exit(1)
    
    auditor = LaravelAuditor(sys.argv[1])
    print(json.dumps(auditor.scan(), indent=2))
