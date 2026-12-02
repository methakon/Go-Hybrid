import sys
import os

# Add project root to path to import mail_client
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import mail_client

targets = [
    {
        "email": "info@howeasybooking.com",
        "subject": "Urgent: Fix for your Howeasy Booking Payment & Image Upload Issues",
        "body": """Hi,

I saw your post about the urgent Laravel bug fixes needed for Howeasy Booking, Mart, and Network. 

I specialize in Laravel technical rescue and can fix the Stripe/PayPal integration and the image upload/blog formatting issues today. Since your platforms are live and losing conversions, I can start immediately and deliver the fixes within 24-48 hours.

I offer a fixed-price rescue service to get your payments flowing again without the marketplace noise.

Are you available for a quick chat or can you provide repo access to start the audit?

Best regards,
Swarna
Lead Technical Rescue Engineer
swarna.s.jobs@gmail.com"""
    },
    {
        "email": "support@physicsassignmenthelp.com",
        "subject": "Urgent: Fix for Writer Registration & Payment Blank Pages",
        "body": """Hi,

I noticed your platform is experiencing critical issues with writer registration and student payment pages (returning blank pages or failing to persist data).

I am a Laravel specialist with experience in high-traffic academic platforms. I can conduct a root-cause audit of your routing and Eloquent persistence layers and restore your conversion flow within 24-48 hours.

I focus on urgent production fixes for Laravel 10 stacks.

Can we discuss the scope to get your registration and ordering system stabilized today?

Best regards,
Swarna
Lead Technical Rescue Engineer
swarna.s.jobs@gmail.com"""
    },
    {
        "email": "info@intellectoutsource.com",
        "subject": "Technical Rescue: Laravel & Payment Gateway Integration",
        "body": """Hi,

I specialize in high-urgency Laravel technical rescue and payment gateway integrations (Stripe, PayPal, Paystack). 

If you have any active projects where checkout is failing or webhooks are not processing reliably, I can step in to audit and fix the root cause within 24-48 hours.

We ensure:
- Zero-leak payment callbacks
- Accurate total/tax calculations
- Verified redirect flows

Would you like to keep my contact for urgent technical escalations?

Best regards,
Swarna
Lead Technical Rescue Engineer
swarna.s.jobs@gmail.com"""
    }
]

for t in targets:
    print(f"Sending to {t['email']}...")
    res = mail_client.send_email(t['email'], t['subject'], t['body'])
    print(f"Result: {res}")
