#!/usr/bin/env python3
import os
import imaplib
import smtplib
from dotenv import load_dotenv

load_dotenv()

email = os.getenv("EMAIL_ADDRESS").strip() if os.getenv("EMAIL_ADDRESS") else None
password = os.getenv("EMAIL_PASSWORD").strip() if os.getenv("EMAIL_PASSWORD") else None

# Remove spaces from app password (Gmail format: "xxxx xxxx xxxx xxxx")
if password:
    password = password.replace(" ", "")

print(f"Email: '{email}'")
print(f"Password length: {len(password) if password else 0}")
print(f"Password (hidden): {'*' * len(password) if password else 'NONE'}")
print()

# Test IMAP
print("=" * 60)
print("Testing IMAP Connection (Gmail)...")
print("=" * 60)
try:
    imap = imaplib.IMAP4_SSL("imap.gmail.com", 993)
    print("[OK] Connected to IMAP server")

    imap.login(email, password)
    print("[OK] IMAP login successful!")
    imap.logout()
except Exception as e:
    print(f"[ERROR] IMAP failed: {type(e).__name__}: {e}")

print()

# Test SMTP
print("=" * 60)
print("Testing SMTP Connection (Gmail)...")
print("=" * 60)
try:
    smtp = smtplib.SMTP("smtp.gmail.com", 587, timeout=10)
    print("[OK] Connected to SMTP server")

    smtp.starttls()
    print("[OK] STARTTLS successful")

    smtp.login(email, password)
    print("[OK] SMTP login successful!")
    smtp.quit()
except smtplib.SMTPAuthenticationError as e:
    print(f"[ERROR] SMTP authentication failed: {e}")
except smtplib.SMTPException as e:
    print(f"[ERROR] SMTP error: {e}")
except Exception as e:
    print(f"[ERROR] SMTP failed: {type(e).__name__}: {e}")
