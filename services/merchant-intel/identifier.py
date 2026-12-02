
import requests
import re

def identify_platform(url):
    try:
        r = requests.get(url, timeout=10)
        html = r.text.lower()
        
        if "wp-content" in html or "woocommerce" in html:
            return "WooCommerce"
        if "shopify.cdn" in html or "cdn.shopify.com" in html:
            return "Shopify"
        if "laravel" in html or "csrf-token" in html:
            return "Laravel"
        if "prestashop" in html:
            return "PrestaShop"
        if "magento" in html:
            return "Magento"
        
        return "Unknown"
    except Exception as e:
        return f"Error: {e}"

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python identifier.py <url>")
    else:
        print(f"Platform: {identify_platform(sys.argv[1])}")
