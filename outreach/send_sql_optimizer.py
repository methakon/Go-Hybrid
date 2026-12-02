
import mail_client
import json
import time

targets = [
    {"name": "Spinx Digital", "email": "hello@spinxdigital.com"},
    {"name": "Digital Octane", "email": "hello@digitaloctane.co"},
    {"name": "Goji Labs", "email": "hello@gojilabs.com"},
    {"name": "Redberry", "email": "hello@redberry.ge"}
]

subject = "Urgent: Senior SQL Performance Audit for your Laravel Portfolios"

body_template = """Hi {name} Team,

I'm reaching out because I noticed you're a premier Laravel partner in Los Angeles. 

Managing a large portfolio of Laravel/PHP applications often leads to a common bottleneck: Database performance. As data grows, legacy queries that worked fine at launch start causing 500 errors and user friction.

I've launched a specialized **SQL Performance Audit** service that uses agentic scanning to identify:
1. Inefficient SELECT * queries.
2. Missing Indexes causing full table scans.
3. N+1 Query Patterns (Eloquent/TypeORM).

We're offering a **Risk-Free Trial**: Send us a `slow-query.log` or a sample of your controller code, and we'll provide the first 3 optimizations for free.

If you have a project that's feeling the weight of its data, I'd love to help your team clear the technical debt.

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

with open("outreach/send_results_sql.json", "w") as f:
    json.dump(results, f, indent=2)
