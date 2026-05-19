#!/usr/bin/env python3
import os
import sys
import logging
from dotenv import load_dotenv

from agent.summarize import run_summarization_agent
from agent.deliver import send_summary_email

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def main():
    """
    Main entry point for the daily email summary agent.
    Orchestrates: fetch emails → summarize with Claude → send report email
    """
    load_dotenv()

    email_address = os.getenv("EMAIL_ADDRESS")
    password = os.getenv("EMAIL_PASSWORD")
    recipient_email = os.getenv("RECIPIENT_EMAIL")
    anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")

    missing_env = []
    for var in ["EMAIL_ADDRESS", "EMAIL_PASSWORD", "RECIPIENT_EMAIL", "ANTHROPIC_API_KEY"]:
        if not os.getenv(var):
            missing_env.append(var)

    if missing_env:
        logger.error(f"Missing required environment variables: {', '.join(missing_env)}")
        logger.error("Please ensure .env file is properly configured")
        return 1

    try:
        logger.info("="*60)
        logger.info("Starting Daily Email Summary Agent")
        logger.info("="*60)

        logger.info("Step 1: Running Claude summarization agent...")
        summary = run_summarization_agent(
            email_address=email_address,
            password=password,
        )

        logger.info(f"Summary generated ({len(summary)} characters)")

        logger.info("Step 2: Sending summary email...")

        success = send_summary_email(
            email_address=email_address,
            password=password,
            recipient_email=recipient_email,
            summary_markdown=summary,
        )

        if success:
            logger.info("="*60)
            logger.info("✓ Daily email summary completed successfully")
            logger.info("="*60)
            return 0
        else:
            logger.error("Failed to send summary email")
            return 1

    except Exception as e:
        logger.exception(f"Unexpected error in main: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
