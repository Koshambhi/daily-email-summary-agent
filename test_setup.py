#!/usr/bin/env python3
"""
Quick setup verification script.
Tests that all dependencies are installed and .env is properly configured.
"""
import os
import sys
from pathlib import Path

def check_env_file():
    """Check if .env exists and has all required variables."""
    env_path = Path(".env")
    if not env_path.exists():
        print("[ERROR] .env file not found")
        return False

    required_vars = [
        "EMAIL_ADDRESS",
        "EMAIL_PASSWORD",
        "RECIPIENT_EMAIL",
        "ANTHROPIC_API_KEY",
    ]

    from dotenv import load_dotenv
    load_dotenv()

    missing = []
    for var in required_vars:
        value = os.getenv(var)
        if not value or value.startswith("your-"):
            missing.append(var)
        else:
            if "PASSWORD" in var or "API_KEY" in var:
                display = f"{value[:4]}***{value[-4:]}" if len(value) > 8 else "***"
            else:
                display = value
            print(f"[OK] {var}: {display}")

    if missing:
        print(f"[ERROR] Missing or placeholder values: {', '.join(missing)}")
        return False

    print("[OK] .env configured correctly")
    return True


def check_dependencies():
    """Check if all required packages are installed."""
    required = ["anthropic", "dotenv"]
    missing = []

    for package in required:
        try:
            __import__(package)
            print(f"[OK] {package}")
        except ImportError:
            missing.append(package)

    if missing:
        print(f"[ERROR] Missing packages: {', '.join(missing)}")
        print(f"   Run: pip install -r requirements.txt")
        return False

    print("[OK] All dependencies installed")
    print("[OK] IMAP & SMTP (built-in Python modules)")
    return True


def check_project_structure():
    """Check if project files exist."""
    required_files = [
        "agent/__init__.py",
        "agent/email_tool.py",
        "agent/summarize.py",
        "agent/deliver.py",
        "config/__init__.py",
        "config/settings.py",
        "main.py",
        "requirements.txt",
    ]

    missing = []
    for file in required_files:
        path = Path(file)
        if path.exists():
            print(f"[OK] {file}")
        else:
            missing.append(file)

    if missing:
        print(f"[ERROR] Missing files: {', '.join(missing)}")
        return False

    print("[OK] Project structure complete")
    return True


def main():
    print("="*60)
    print("Daily Email Summary Agent — Setup Verification (Gmail Version)")
    print("="*60)

    print("\n1. Checking project structure...")
    struct_ok = check_project_structure()

    print("\n2. Checking dependencies...")
    deps_ok = check_dependencies()

    print("\n3. Checking .env configuration...")
    env_ok = check_env_file()

    print("\n" + "="*60)
    if struct_ok and deps_ok and env_ok:
        print("[OK] All checks passed! Ready to run: python main.py")
        return 0
    else:
        print("[ERROR] Setup incomplete. See above for missing items.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
