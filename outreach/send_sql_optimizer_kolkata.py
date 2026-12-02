
import mail_client
import json
import time

targets = [
    {"name": "Capital Numbers", "email": "info@capitalnumbers.com"},
    {"name": "Brainium", "email": "info@brainiuminfotech.com"},
    {"name": "Unified Infotech", "email": "info@unifiedinfotech.net"},
    {"name": "Kreative Machinez", "email": "info@kreativemachinez.com"},
    {"name": "Innovination", "email": "info@innovination.com"},
    {"name": "Skyram Technologies", "email": "hi@skyramtechnologies.com"}
]

subject = "Urgent: Senior SQL Performance Audit for your Laravel Portfolios"

body_template = """Hi {name} Team,

I'm reaching out because I noticed your agency handles significant Laravel/PHP portfolios.

Managing high-traffic applications often leads to a common bottleneck: Database performance. As data grows, legacy queries that worked fine at launch start causing slow response times and user friction.

I've launched a specialized **SQL Performance Audit** service that identifies:
1. Inefficient SELECT * queries.
2. Missing Indexes causing full table scans.
3. N+1 Query Patterns (Eloquent/TypeORM).

We're offering a **Risk-Free Trial**: Send us a `slow-query.log` or a sample of your controller code, and we'll provide the first 3 optimizations for free.

If you have a client project that's feeling the weight of its data, I'd love to help your team clear the technical debt.

Best regards,
Swarna Sekhar Dhar
Senior Backend Architect
swarna.s.jobs@gmail.com
"""

results = []
for t in targets:
    print(f"Sending to {t['name']} ({t['email']})...")
    body = body_template.format(name=t['name'])
    try:
        res = mail_client.send_email(t['email'], subject, body)
        results.append({"email": t['email'], "status": res['status'], "timestamp": time.time()})
        print(f"Result: {res['status']}")
    except Exception as e:
        results.append({"email": t['email'], "status": "failed", "error": str(e), "timestamp": time.time()})
        print(f"Failed: {e}")
    time.sleep(2) # Anti-spam

with open("outreach/send_results_sql_kolkata.json", "w") as f:
    json.dump(results, f, indent=2)
