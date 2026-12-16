# Telegram IT & HR Helpdesk (Voice Notes)

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

An internal helpdesk on Telegram. Employees type or send a voice note; voice is transcribed, and a Claude agent answers from the IT and HR handbook or logs a support ticket in Google Sheets.

Built for teams on the move who would rather send a quick voice note than fill in a ticket form.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **New Telegram Message** (Telegram Trigger) → **Helpdesk Settings** (Set) holds the company name, handbook link, tickets sheet, chat ID and employee name.
2. **Voice Note?** (If):
   - Voice: **Download Voice Note** (Telegram) → **Transcribe Voice Note** (OpenAI) → **Use Transcript** (Set).
   - Text: **Use Typed Text** (Set).
3. **Helpdesk Agent** (AI Agent with **Claude Model**, **Chat Memory** per chat) uses:
   - **Read Helpdesk Handbook** (Google Docs) for how-to answers, in numbered steps.
   - **Log Support Ticket** (Google Sheets, append) when something is broken or needs access, and gives the employee the ticket reference.
4. **Reply on Telegram** sends the answer back to the same chat.

## Sample result

From a test run with a sample voice note. Transcript: "Hi, my laptop won't connect to the office VPN since this morning, it says authentication failed. Can you help?"

> Sorry about that, Leo. The handbook says this error usually means your password has expired. Try this:
>
> 1. Go to password.yourcompany.com and reset your password.
> 2. Wait 5 minutes.
> 3. Open GlobalProtect and check the portal is vpn.yourcompany.com.
> 4. Sign in with your work email and your new password.
>
> If it still fails, tell me and I'll raise an IT ticket for you.

## Setup (about 15 minutes)

1. **Telegram** — create a bot with @BotFather and connect its token on **New Telegram Message**, **Download Voice Note** and **Reply on Telegram**.
2. **Helpdesk Settings** — set your company name, the handbook Google Doc URL and the tickets Google Sheet ID.
3. **OpenAI** — connect an account on **Transcribe Voice Note**.
4. **Google Docs / Sheets** — connect accounts on **Read Helpdesk Handbook** and **Log Support Ticket** (sheet columns: Title, Team, Urgency, Details, Employee, Telegram Chat, Status, Created).
5. **Anthropic** — connect an account on **Claude Model**.
6. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Voice and text take the same path.** Both become one `question` field before the agent sees them.
- **Self-help first.** The agent tries the handbook before logging a ticket.
- **Tickets in a sheet.** Simple to start with; swap the tool for Jira or Freshservice later.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
