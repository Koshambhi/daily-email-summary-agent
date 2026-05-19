# Daily Email Summary Agent — Project Documentation

## Overview

A Claude AI agent that reads Outlook emails from the last 24 hours via IMAP, categorizes them, and delivers a formatted daily summary at 10 AM via email. Built as a learning project for cloud architect certification (Claude API, MCPs, agent patterns, cloud scheduling).

## Implementation: IMAP + SMTP (Gmail + Claude API)

**Status**: Implementation complete. Ready to test and deploy.

### Architecture

```
[Schedule: 10 AM daily via Windows Task Scheduler]
         │
         ▼
  main.py (entry)
         │
         ▼
  IMAP Connection (imap.gmail.com:993)
  Gmail account + app-specific password
         │
  SEARCH SINCE {24h ago} INBOX
         │
         ▼
  Claude API (Anthropic SDK)
  Tool use agentic loop
         │
  Tool: get_emails_last_24h → fetches via IMAP
  Claude categorizes + summarizes
         │
         ▼
  Deliver report:
  → Send via SMTP (smtp.gmail.com:587)
    Gmail account + app-specific password
```

### Setup Steps

1. **Ensure Python 3.9+** is installed
   ```powershell
   python --version
   ```

2. **Create virtual environment**
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. **Install dependencies** (minimal — only anthropic + dotenv)
   ```powershell
   pip install -r requirements.txt
   ```

4. **Get Anthropic API key** (one-time):
   - Go to [console.anthropic.com](https://console.anthropic.com)
   - Sign in or create account
   - Click **API keys** → **+ Create key**
   - Copy the key

5. **Fill in .env** (Gmail app-specific password)
   ```
   EMAIL_ADDRESS=your-email@gmail.com
   EMAIL_PASSWORD=xxxx xxxx xxxx xxxx
   RECIPIENT_EMAIL=your-email@gmail.com
   ANTHROPIC_API_KEY=sk-ant-v3-...
   ```
   **Note**: For EMAIL_PASSWORD, use a [Gmail app-specific password](https://support.google.com/accounts/answer/185833), not your regular Gmail password. Spaces in the password are automatically removed during login.

6. **Test locally**
   ```powershell
   python test_setup.py          # Verify config
   python main.py                 # Run the agent once
   ```
   You should receive an email in your Outlook inbox within 60 seconds.

### File Structure

```
CCA-F/
├── agent/
│   ├── __init__.py
│   ├── email_tool.py        # IMAP email fetcher
│   ├── summarize.py         # Claude agentic loop
│   └── deliver.py           # SMTP email sender
├── config/
│   ├── __init__.py
│   └── settings.py          # Categories, prompts, config
├── main.py                  # Entry point
├── test_setup.py            # Setup verification
├── requirements.txt
├── .env                     # (Git-ignored, credentials here)
├── .gitignore
└── CLAUDE.md                # This file
```

### Environment Variables

| Variable | Purpose | Example |
|---|---|---|
| `EMAIL_ADDRESS` | Your Gmail email address | `your.email@gmail.com` |
| `EMAIL_PASSWORD` | Gmail app-specific password (16 chars, spaces OK) | `xxxx xxxx xxxx xxxx` |
| `RECIPIENT_EMAIL` | Where to send summary (usually same as EMAIL_ADDRESS) | `your.email@gmail.com` |
| `ANTHROPIC_API_KEY` | Claude API key | `sk-ant-v3-...` |

**Security Note**: `.env` is in `.gitignore` — never commit credentials.

**Gmail App Password**: Generate at [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords). If 2FA is disabled, use your regular Gmail password instead.

## Email Categories

The agent categorizes emails into:

1. **PR Reviews** — Code review requests (GitHub, GitLab, ADO)
2. **Datadog / Monitoring Alerts** — Automated monitoring alerts
3. **Action Required** — Emails needing a response from you
4. **Company Announcements** — All-hands, HR updates, policy changes
5. **FYI / Low Priority** — Newsletters, digests, automated notifications
6. **Other** — Anything not fitting above

Customizable in `config/settings.py` → `CATEGORIES` dict.

## How It Works

### email_tool.py — IMAP Email Fetcher
- Connects to `imap.gmail.com` via SSL
- Authenticates with Gmail account + app-specific password (spaces auto-stripped)
- Searches for emails since 24 hours ago
- Parses email headers (subject, from, date, body preview)
- Returns JSON-formatted email list to Claude

### summarize.py — Claude Agent Loop
- Implements agentic loop with tool use (`tool_use` / `tool_result`)
- Claude calls `get_emails_last_24h` tool to fetch emails
- Claude categorizes and summarizes
- Returns final Markdown report

### deliver.py — SMTP Email Sender
- Connects to `smtp.gmail.com` via STARTTLS
- Authenticates with Gmail account + app-specific password (spaces auto-stripped)
- Converts Markdown summary to HTML
- Sends formatted email to recipient

### config/settings.py — Configuration
- Category definitions
- Claude model (Haiku for cost savings)
- Max tokens (2048)
- System prompt with categorization instructions

## Scheduling on Windows Task Scheduler

Once tested locally, schedule daily 10 AM execution:

```powershell
schtasks /create /tn "DailyEmailSummary" `
  /tr "python C:\Users\koshambhi_vyas\EPAM-INRT\CCA-F\main.py" `
  /sc daily /st 10:00
```

To verify:
```powershell
schtasks /query /tn "DailyEmailSummary" /fo list
```

To delete:
```powershell
schtasks /delete /tn "DailyEmailSummary" /f
```

## Customization

### Change email categories
Edit `config/settings.py` → `CATEGORIES` dict

### Change Claude model
Edit `config/settings.py` → `CLAUDE_MODEL` (currently `claude-haiku-4-5-20251001`)

### Change system prompt
Edit `config/settings.py` → `SYSTEM_PROMPT`

### Adjust email lookback window
Edit `config/settings.py` → `EMAIL_FETCH_CONFIG["hours_lookback"]`

## Troubleshooting

### "IMAP login failed" or "SMTP authentication failed"
- Verify `EMAIL_ADDRESS` is your full Gmail address (e.g., `your.email@gmail.com`)
- Ensure `EMAIL_PASSWORD` is a [Gmail app-specific password](https://myaccount.google.com/apppasswords), not your regular Gmail password
- If you have 2FA disabled, use your regular Gmail password instead
- Try removing spaces from the password manually: the code auto-strips them, but verify in .env

### "SMTP error while sending email"
- Same as IMAP login — verify app password is correct
- Ensure `RECIPIENT_EMAIL` is a valid Gmail address
- Check that your Gmail account allows sending emails (not suspended)

### "Missing or placeholder values" in test_setup.py
- Ensure all 4 variables in `.env` are filled in
- Variables should not start with `your-` (those are placeholders)

### No emails in summary
- The filter looks back 24 hours from now
- If last email was >24h ago, summary will have "No emails"
- Run test on a day with recent email activity

### "Failed to connect to IMAP server"
- Check email address and password are correct
- Verify you can log in to [gmail.com](https://gmail.com) manually
- Ensure you're using an app-specific password if 2FA is enabled
- Check that IMAP is enabled: Settings → Forwarding and POP/IMAP → Enable IMAP

## Learning Objectives Covered

| Topic | File(s) |
|---|---|
| Claude API + tool use | `agent/summarize.py` — agentic loop |
| MCP tool spec patterns | `agent/summarize.py` — tool schema |
| IMAP protocol | `agent/email_tool.py` |
| SMTP protocol | `agent/deliver.py` |
| Agent patterns | `agent/summarize.py` — iterative tool calling |
| Cloud scheduling | Windows Task Scheduler (Phase 1) → Azure Functions (Phase 2) |
| Email parsing | `agent/email_tool.py` — MIME header decoding |

## Future: Phase 2 (Cloud Deployment)

To deploy to **Azure Functions** for serverless scheduling:

1. Create Azure Function App with Timer Trigger
2. Store credentials in Azure Key Vault
3. Update `main.py` for Azure Functions signature:
   ```python
   import azure.functions as func
   
   @app.timer_trigger(schedule="0 0 10 * * *", ...)
   def daily_email_summary(myTimer: func.TimerRequest) -> None:
       return main()
   ```
4. Use Managed Identity for Key Vault access (no hardcoded credentials)

---

**For questions or issues**: Check `.claude/plans/want-to-create-a-serialized-backus.md` for the full project plan.
