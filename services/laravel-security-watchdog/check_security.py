import requests
import json
import subprocess

def get_latest_advisories():
    # Fetch from GitHub Security Advisories for laravel/framework
    url = "https://api.github.com/repos/laravel/framework/security-advisories"
    response = requests.get(url)
    if response.status_code == 200:
        return response.json()
    return []

def check_vulnerabilities():
    advisories = get_latest_advisories()
    print(f"Found {len(advisories)} advisories.")
    for adv in advisories[:5]:
        print(f"- {adv['summary']} ({adv['severity']}): {adv['html_url']}")

if __name__ == "__main__":
    check_vulnerabilities()
