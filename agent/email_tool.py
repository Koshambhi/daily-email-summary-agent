import imaplib
import logging
import email
from datetime import datetime, timedelta, timezone
from email.header import decode_header
from typing import Optional

logger = logging.getLogger(__name__)

IMAP_SERVER = "imap.gmail.com"
IMAP_PORT = 993


def connect_to_imap(email_address: str, password: str) -> imaplib.IMAP4_SSL:
    """
    Connect to Gmail IMAP server.
    """
    try:
        logger.info(f"Connecting to IMAP server for {email_address}")
        # Remove spaces from app password (Gmail format: "xxxx xxxx xxxx xxxx")
        clean_password = password.replace(" ", "")
        imap = imaplib.IMAP4_SSL(IMAP_SERVER, IMAP_PORT)
        imap.login(email_address, clean_password)
        logger.info("Successfully connected to IMAP server")
        return imap
    except imaplib.IMAP4.error as e:
        logger.error(f"IMAP login failed: {e}")
        raise Exception(f"Failed to connect to IMAP: {str(e)}")


def fetch_emails(
    email_address: str,
    password: str,
    max_results: int = 50,
) -> list:
    """
    Fetch emails from the last 24 hours from Gmail via IMAP.
    Returns a list of email dictionaries with subject, from, date, and preview.
    """
    imap = connect_to_imap(email_address, password)

    try:
        imap.select("INBOX")

        since_date = (datetime.now(timezone.utc) - timedelta(hours=24)).strftime("%d-%b-%Y")
        logger.info(f"Searching for emails since {since_date}")

        status, message_ids = imap.search(None, f"SINCE {since_date}")

        if status != "OK":
            logger.error(f"Failed to search emails: {status}")
            return []

        message_id_list = message_ids[0].split()
        logger.info(f"Found {len(message_id_list)} emails in last 24 hours")

        if len(message_id_list) > max_results:
            message_id_list = message_id_list[-max_results:]

        emails = []
        for msg_id in reversed(message_id_list):
            try:
                status, msg_data = imap.fetch(msg_id, "(RFC822)")
                if status != "OK":
                    continue

                msg = email.message_from_bytes(msg_data[0][1])
                formatted = format_email_for_claude(msg)
                emails.append(formatted)

            except Exception as e:
                logger.warning(f"Failed to parse email {msg_id}: {e}")
                continue

        logger.info(f"Successfully parsed {len(emails)} emails")
        return emails

    finally:
        imap.close()
        imap.logout()


def decode_mime_header(header_str: Optional[str]) -> str:
    """
    Decode MIME-encoded email headers.
    """
    if not header_str:
        return ""

    try:
        decoded_parts = decode_header(header_str)
        decoded_str = ""

        for part, charset in decoded_parts:
            if isinstance(part, bytes):
                try:
                    decoded_str += part.decode(charset or "utf-8", errors="ignore")
                except (LookupError, TypeError):
                    decoded_str += part.decode("utf-8", errors="ignore")
            else:
                decoded_str += part

        return decoded_str.strip()
    except Exception:
        return header_str or ""


def get_email_body_preview(msg: email.message.Message, max_chars: int = 200) -> str:
    """
    Extract a preview of the email body (plain text or HTML stripped).
    """
    body = ""

    if msg.is_multipart():
        for part in msg.walk():
            content_type = part.get_content_type()
            if content_type == "text/plain":
                try:
                    body = part.get_payload(decode=True).decode("utf-8", errors="ignore")
                    break
                except Exception:
                    continue
            elif content_type == "text/html" and not body:
                try:
                    html = part.get_payload(decode=True).decode("utf-8", errors="ignore")
                    body = html.replace("<br>", "\n").replace("<br/>", "\n")
                    import re
                    body = re.sub(r"<[^>]+>", "", body)
                    break
                except Exception:
                    continue
    else:
        try:
            body = msg.get_payload(decode=True).decode("utf-8", errors="ignore")
        except Exception:
            body = msg.get_payload()

    body = body.strip()
    if len(body) > max_chars:
        body = body[:max_chars] + "..."

    return body


def format_email_for_claude(msg: email.message.Message) -> dict:
    """
    Extract and format an email for Claude analysis.
    """
    subject = decode_mime_header(msg.get("subject", "(No subject)"))
    from_addr = decode_mime_header(msg.get("from", "Unknown"))
    date_str = msg.get("date", "")
    body_preview = get_email_body_preview(msg)

    return {
        "subject": subject,
        "from": from_addr,
        "date": date_str,
        "bodyPreview": body_preview,
    }
