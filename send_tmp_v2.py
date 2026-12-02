
import mail_client
import sys
import json

to = sys.argv[1]
subject = sys.argv[2]
body = sys.argv[3]

res = mail_client.send_email(to, subject, body)
print(json.dumps(res))
