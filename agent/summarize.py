import json
import logging
import anthropic

from agent.email_tool import fetch_emails
from config.settings import CLAUDE_MODEL, MAX_TOKENS, SYSTEM_PROMPT

logger = logging.getLogger(__name__)


def run_summarization_agent(
    email_address: str,
    password: str,
) -> str:
    """
    Run the Claude agent with tool use to fetch and summarize emails.

    Returns the final summarization as a string.
    """
    client = anthropic.Anthropic()

    tools = [
        {
            "name": "get_emails_last_24h",
            "description": "Fetch all emails received in the last 24 hours from Gmail inbox",
            "input_schema": {
                "type": "object",
                "properties": {
                    "max_results": {
                        "type": "integer",
                        "description": "Maximum number of emails to return (default 50)",
                        "default": 50,
                    }
                },
                "required": [],
            },
        }
    ]

    messages = [
        {
            "role": "user",
            "content": "Please fetch my emails from the last 24 hours and provide a categorized summary with action items.",
        }
    ]

    logger.info("Starting Claude email summarization agent")

    while True:
        response = client.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=MAX_TOKENS,
            system=SYSTEM_PROMPT,
            tools=tools,
            messages=messages,
        )

        logger.info(f"Claude response stop_reason: {response.stop_reason}")

        if response.stop_reason == "end_turn":
            for block in response.content:
                if block.type == "text":
                    logger.info("Agent completed successfully")
                    return block.text
            return ""

        messages.append({"role": "assistant", "content": response.content})

        tool_results = []
        for block in response.content:
            if block.type == "tool_use" and block.name == "get_emails_last_24h":
                logger.info(f"Claude requested tool: {block.name}")

                max_results = block.input.get("max_results", 50)

                try:
                    emails = fetch_emails(
                        email_address=email_address,
                        password=password,
                        max_results=max_results,
                    )

                    email_json = json.dumps(emails, indent=2, default=str)

                    logger.info(f"Fetched {len(emails)} emails for Claude")

                    tool_results.append(
                        {
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": email_json,
                        }
                    )

                except Exception as e:
                    logger.error(f"Error fetching emails: {e}")
                    tool_results.append(
                        {
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": f"Error fetching emails: {str(e)}",
                            "is_error": True,
                        }
                    )

        if tool_results:
            messages.append({"role": "user", "content": tool_results})
