import stripe
import sys

# Mock configuration
STRIPE_API_KEY = "sk_test_..." # To be provided by user
SHEET_ID = sys.argv[1] if len(sys.argv) > 1 else "sample_id"

def create_checkout_session(product_name, amount_cents):
    # This would normally use stripe.checkout.Session.create
    print(f"Generated Stripe Checkout link for {product_name} at {amount_cents/100} USD")
    return "https://checkout.stripe.com/pay/cs_test_..."

if __name__ == "__main__":
    print(f"Reading products from Sheet: {SHEET_ID}")
    # Mock row processing
    create_checkout_session("Custom Technical Audit", 9900)
