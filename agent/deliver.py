import smtplib
import logging
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

logger = logging.getLogger(__name__)

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587


def send_summary_email(
    email_address: str,
    password: str,
    recipient_email: str,
    summary_markdown: str,
) -> bool:
    """
    Send the email summary to the recipient via Gmail SMTP.
    Returns True if successful, False otherwise.
    """
    try:
        logger.info(f"Connecting to SMTP server to send email")

        # Remove spaces from app password (Gmail format: "xxxx xxxx xxxx xxxx")
        clean_password = password.replace(" ", "")

        smtp = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        smtp.starttls()
        smtp.login(email_address, clean_password)

        date_str = datetime.now().strftime("%A, %B %d, %Y")
        subject = f"📬 Daily Email Summary — {date_str}"

        html_body = markdown_to_html(summary_markdown)

        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = email_address
        msg["To"] = recipient_email

        text_part = MIMEText(summary_markdown, "plain")
        html_part = MIMEText(html_body, "html")

        msg.attach(text_part)
        msg.attach(html_part)

        smtp.sendmail(email_address, recipient_email, msg.as_string())
        smtp.quit()

        logger.info(f"Successfully sent summary email to {recipient_email}")
        return True

    except smtplib.SMTPException as e:
        logger.error(f"SMTP error while sending email: {e}")
        return False
    except Exception as e:
        logger.error(f"Failed to send email: {e}")
        return False


def markdown_to_html(markdown_text: str) -> str:
    """
    Convert Markdown to basic HTML.
    Handles: headers, bold, code blocks, lists, and line breaks.
    """
    import re

    html = markdown_text

    # Convert markdown headers to HTML
    html = re.sub(r"^### (.*?)$", r"<h3>\1</h3>", html, flags=re.MULTILINE)
    html = re.sub(r"^## (.*?)$", r"<h2>\1</h2>", html, flags=re.MULTILINE)
    html = re.sub(r"^# (.*?)$", r"<h1>\1</h1>", html, flags=re.MULTILINE)

    # Convert bold
    html = re.sub(r"\*\*(.*?)\*\*", r"<strong>\1</strong>", html)

    # Convert inline code
    html = re.sub(r"`(.*?)`", r"<code>\1</code>", html)

    # Convert lists (bullet points)
    html = re.sub(r"^- (.*?)$", r"<li>\1</li>", html, flags=re.MULTILINE)

    # Wrap consecutive list items in <ul>
    html = re.sub(r"(<li>.*?</li>)", r"<ul>\1</ul>", html, flags=re.DOTALL)

    # Clean up multiple closing tags
    html = re.sub(r"</ul>\s*<ul>", "", html)

    # Convert line breaks (double newline = paragraph, single newline = br)
    html = re.sub(r"\n\n+", "</p><p>", html)
    html = re.sub(r"\n(?!<)", "<br>", html)

    # Wrap in paragraph tags
    if html and not html.startswith("<h"):
        html = f"<p>{html}</p>"

    # Wrap final HTML
    css_style = """
    <style>
        body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
        h1, h2, h3 { color: #1f5296; margin-top: 20px; }
        strong { color: #333; }
        code { background-color: #f4f4f4; padding: 2px 4px; border-radius: 3px; }
        ul { margin: 10px 0; padding-left: 20px; }
        li { margin: 5px 0; }
    </style>
    """

    return f"""
    <html>
    <head>{css_style}</head>
    <body>
        {html}
    </body>
    </html>
    """
