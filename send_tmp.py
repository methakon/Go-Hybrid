
import sys
sys.path.append("/home/ubuntu/projects/earnmoney")
import mail_client
to = "howeasynetwork@gmail.com"
subject = "Urgent: Howeasy Booking payment gateway & image upload fixes"
body = r"""Hi Prince Herzel,

I saw your recent post regarding the urgent needs for Howeasy Booking and the broader ecosystem (Mart, Network, Music). 

I specialize in Laravel/PHP rescue work and noticed the specific blockers you're facing:
1. Payment Gateway Integration (Stripe/PayPal) failing to complete end-to-end.
2. Description editor bugs (multi-image upload and blog decoding issues).
3. Mobile responsiveness and dashboard UI/UX enhancements.

I can jump in RIGHT NOW to stabilize these live flows. I have extensive experience with CodeCanyon-based Laravel scripts and payment webhooks.

My Offer:
- Fixed-price rescue for the critical payment and editor bugs.
- 24-48 hour turnaround.
- Immediate start to ensure your platforms are ready for the LA market launch.

If you're still looking for an immediate fix to get Howeasy Booking fully functional, let me know. I'm ready to start today.

Best,
Swarna
Technical Lead | 15+ years Laravel/PHP experience
"""
result = mail_client.send_email(to, subject, body)
print(result)
