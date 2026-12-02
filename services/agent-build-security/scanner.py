
import requests
import sys

def check_laravel_env(url):
    target = f"{url.rstrip('/')}/.env"
    try:
        response = requests.get(target, timeout=5)
        if response.status_code == 200 and "APP_KEY" in response.text:
            return True, ".env file is publicly accessible!"
        return False, "Passed"
    except Exception as e:
        return None, str(e)

def check_debug_mode(url):
    # Try to trigger an error or check common signs
    pass

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python scanner.py <url>")
        sys.exit(1)
    
    url = sys.argv[1]
    is_vuln, msg = check_laravel_env(url)
    print(f"Checking {url}...")
    print(f"Env Check: {msg}")
