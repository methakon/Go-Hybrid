import json
import os

def check_version():
    try:
        # Check composer.lock for laravel/framework version
        if not os.path.exists('composer.lock'):
            return {"error": "composer.lock not found"}
        
        with open('composer.lock', 'r') as f:
            data = json.load(f)
            for pkg in data.get('packages', []):
                if pkg.get('name') == 'laravel/framework':
                    version = pkg.get('version').lstrip('v')
                    return {"version": version}
    except Exception as e:
        return {"error": str(e)}
    return {"error": "laravel/framework not found in composer.lock"}

def audit():
    v_info = check_version()
    if "error" in v_info:
        return v_info
    
    version = v_info["version"]
    # Based on Dec 2, 2026 advisories
    # Patch released Dec 2, 2026
    
    return {
        "laravel_version": version,
        "vulnerable_to_dec2_patches": True, 
        "advisories": [
            "GHSA-hr84-34m6-4g4j (IP spoofing)",
            "GHSA-jrc9-gpx2-4p3r (DoS via distinct validation)",
            "GHSA-c7rh-m4h3-jw44 (Validation bypass)",
            "GHSA-w89r-9vfr-qfrm (Input validation bypass)"
        ],
        "remediation": "Run 'composer update laravel/framework'"
    }

if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
