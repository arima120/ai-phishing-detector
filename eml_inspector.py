import re
from email import policy
from email.parser import BytesParser
from email.utils import parseaddr
from urllib.parse import urlsplit


def inspect_email(raw):
    if not isinstance(raw, bytes):
        raise TypeError("Email content must be bytes.")
    if len(raw) > 2_000_000:
        raise ValueError("Maximum file size is 2 MB.")

    msg = BytesParser(policy=policy.default).parsebytes(raw)
    sender = str(msg.get("From", ""))
    reply_to = str(msg.get("Reply-To", ""))
    subject = str(msg.get("Subject", ""))
    part = msg.get_body(preferencelist=("plain", "html"))
    body = part.get_content() if part else ""
    if not isinstance(body, str):
        body = ""

    def domain(address):
        return parseaddr(address)[1].rpartition("@")[2].lower()

    sender_domain = domain(sender)
    reply_domain = domain(reply_to)
    links = sorted(set(re.findall(r"""https?://[^\s<>"']+""", body, re.I)))
    urls = []
    for link in links[:100]:
        try:
            host = urlsplit(link).hostname or ""
        except ValueError:
            host = "Invalid URL"
        urls.append({"url": link, "host": host})

    attachments = [
        {"filename": part.get_filename() or "(unnamed)", "type": part.get_content_type()}
        for part in msg.iter_attachments()
    ]

    return {
        "from": sender,
        "reply_to": reply_to,
        "subject": subject,
        "date": str(msg.get("Date", "")),
        "authentication_results": str(msg.get("Authentication-Results", "Not supplied")),
        "body": body,
        "urls": urls,
        "attachments": attachments,
        "sender_reply_mismatch": bool(sender_domain and reply_domain and sender_domain != reply_domain),
    }
