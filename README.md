# Daily Email Summary Agent

A Claude AI agent that reads your Gmail emails from the last 24 hours via IMAP, categorizes them, and delivers a formatted summary email every day at 10 AM.

**Gmail-based** — uses IMAP + SMTP directly with Gmail's app-specific passwords. **Learning project** covering: Claude API, tool use, agent patterns, email protocols, cloud scheduling.

## Quick Start

### 1. Install dependencies
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Get API key

1. Go to [console.anthropic.com](https://console.anthropic.com)
2. Sign in or create account
3. Click **API keys** → **+ Create key**
4. Copy the key

### 3. Configure .env

Edit `.env` and fill in:

```
EMAIL_ADDRESS=your.name@gmail.com
EMAIL_PASSWORD=xxxx xxxx xxxx xxxx
RECIPIENT_EMAIL=your.name@gmail.com
ANTHROPIC_API_KEY=sk-ant-v3-...
```

**Gmail app-specific password**: Generate at [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords). If 2FA is disabled, use your regular Gmail password instead. Spaces in the password are automatically handled.

**Security**: `.env` is in `.gitignore` — never commit it.

### 4. Test locally

```powershell
python test_setup.py          # Verify everything is configured
python main.py                 # Run the agent once
```

Check your gmail inbox — you should receive a summary email within 60 seconds.

### 5. Schedule daily 10 AM execution (Windows Task Scheduler)

```powershell
schtasks /create /tn "DailyEmailSummary" `
  /tr "python C:\Users\koshambhi_vyas\EPAM-INRT\CCA-F\main.py" `
  /sc daily /st 10:00
```

To verify the task was created:
```powershell
schtasks /query /tn "DailyEmailSummary" /fo list
```

To delete the task:
```powershell
schtasks /delete /tn "DailyEmailSummary" /f
```

## What the agent does

1. **Fetches emails** from the last 24 hours via IMAP (imap.gmail.com)
2. **Categorizes them** into:
   - PR Reviews
   - Datadog / Monitoring Alerts
   - Action Required
   - Company Announcements
   - FYI / Low Priority
   - Other
3. **Summarizes** with Claude (using tool use to fetch and categorize)
4. **Sends a report** email to you via SMTP (smtp.gmail.com)

## Project structure

```
agent/
  ├── email_tool.py      # IMAP email fetcher
  ├── summarize.py       # Claude agentic loop with tool use
  └── deliver.py         # SMTP email sender

config/
  └── settings.py        # Categories, prompts, Claude config

main.py                  # Entry point (called by Task Scheduler)
test_setup.py           # Verify configuration is correct
CLAUDE.md               # Detailed project documentation
```

## Customization

### Change email categories
Edit `config/settings.py` → `CATEGORIES` dict

### Change Claude model or token limit
Edit `config/settings.py` → `CLAUDE_MODEL`, `MAX_TOKENS`

### Change system prompt
Edit `config/settings.py` → `SYSTEM_PROMPT`

### Adjust email lookback window
Edit `config/settings.py` → `EMAIL_FETCH_CONFIG["hours_lookback"]`

## Troubleshooting

### "IMAP login failed" or "SMTP authentication failed"
- Verify `EMAIL_ADDRESS` is your full Gmail address (e.g., `your.email@gmail.com`)
- Ensure `EMAIL_PASSWORD` is a [Gmail app-specific password](https://myaccount.google.com/apppasswords), not your regular Gmail password
- If you have 2FA disabled, use your regular Gmail password instead
- Try removing spaces from the password manually (the code auto-strips them)
- Verify you can log in to [gmail.com](https://gmail.com) manually

### "SMTP error while sending email"
- Same as IMAP login — verify app password is correct
- Ensure `RECIPIENT_EMAIL` is a valid Gmail address
- Check that your Gmail account allows sending emails (not suspended)

### "Missing or placeholder values"
- Make sure all 4 variables in `.env` are filled in
- Values like `your-api-key` are placeholders — replace with real values

### "No emails in summary"
- The filter looks back exactly 24 hours
- If all your emails are older than 24 hours, you'll get an empty summary
- Test on a busy day with recent email activity

## For Learning

This project demonstrates:
- ✓ **Claude API tool use**: Agentic loops with `tool_use` / `tool_result` content blocks
- ✓ **MCP tool schema**: Tool definitions compatible with Model Context Protocol
- ✓ **Email protocols**: IMAP for reading, SMTP for sending
- ✓ **Agent patterns**: Iterative tool calling, error handling, context management
- ✓ **Task scheduling**: Windows Task Scheduler (Phase 1) → Azure Functions (Phase 2)

See `CLAUDE.md` for detailed learning objectives mapped to code files.

## Next Steps

1. ✓ Configure `.env` and test locally
2. ✓ Verify email arrives in your inbox
3. ✓ Schedule on Windows Task Scheduler
4. (Optional) Deploy to Azure Functions for serverless scheduling (Phase 2)

---

**Claude model**: Using `claude-haiku-4-5-20251001` for cost efficiency (~10x cheaper than Opus, still capable for email categorization)
