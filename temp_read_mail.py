import mail_client, email
context = mail_client.ssl.create_default_context()
with mail_client.imaplib.IMAP4_SSL(mail_client.IMAP_HOST, mail_client.IMAP_PORT, ssl_context=context) as mail:
    mail.login(mail_client.MAIL_USER, mail_client.MAIL_PASS)
    mail.select('INBOX')
    r, d = mail.fetch('17', '(RFC822)')
    msg = email.message_from_bytes(d[0][1])
    for part in msg.walk():
        if part.get_content_type() == 'text/plain':
            print(part.get_payload(decode=True).decode(errors='ignore'))
