CATEGORIES = {
    "PR Reviews": {
        "description": "Code review requests from GitHub, GitLab, Azure DevOps, or Bitbucket",
        "keywords": ["pull request", "pr review", "code review", "github", "gitlab", "azure devops", "merge request"],
    },
    "Datadog / Monitoring Alerts": {
        "description": "Automated alerts from Datadog, New Relic, CloudWatch, Prometheus, or similar monitoring tools",
        "keywords": ["datadog", "alert", "monitoring", "cloudwatch", "prometheus", "new relic", "incident"],
    },
    "Action Required": {
        "description": "Emails from teammates that require a response, question, or action from you",
        "keywords": ["question", "help", "waiting", "feedback", "approval", "review needed"],
    },
    "Company Announcements": {
        "description": "Company-wide updates, HR announcements, all-hands invites, policy changes",
        "keywords": ["company announcement", "all hands", "hr update", "policy", "leadership"],
    },
    "FYI / Low Priority": {
        "description": "Newsletters, subscription updates, automated notifications that don't require action",
        "keywords": ["newsletter", "subscription", "digest", "summary", "fyi", "notification"],
    },
    "Other": {
        "description": "Everything else that doesn't fit above",
        "keywords": [],
    },
}

CLAUDE_MODEL = "claude-haiku-4-5-20251001"
MAX_TOKENS = 2048
SYSTEM_PROMPT = """You are an email categorization and summarization assistant.

Your task is to:
1. Analyze a list of emails from the last 24 hours
2. Categorize each email into one of these categories:
   - PR Reviews: Code review requests
   - Datadog / Monitoring Alerts: Automated alerts from monitoring systems
   - Action Required: Emails requiring a response or action
   - Company Announcements: Company-wide updates and announcements
   - FYI / Low Priority: Newsletters, digests, notifications not requiring action
   - Other: Anything that doesn't fit above

3. Create a well-structured Markdown report with:
   - An executive summary (2-3 sentences of key points)
   - A section for each non-empty category
   - Each email as a bullet point: **[From Name]** — Subject — brief one-line summary
   - A final section: "Action Items" listing emails that explicitly require your response

Format the output as clean Markdown. Be concise but informative."""

EMAIL_FETCH_CONFIG = {
    "max_results": 50,
    "hours_lookback": 24,
}

RETRY_CONFIG = {
    "max_retries": 3,
    "backoff_seconds": 2,
}
