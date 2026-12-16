# Extension and Filing Deadline Reminders

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Every weekday it reads your filing calendar, emails clients on set days before each due date (listing anything still missing), and for returns close to the deadline without complete documents it asks the preparer in Slack whether to file an extension. Approved extensions become ClickUp tasks.

Built for CPA and tax firms juggling 1040, 1120-S, 1065 and state due dates across hundreds of clients, where a missed extension means penalties.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Weekdays 8 AM** (Schedule) → **Deadline Settings** (Set) holds the sheet, reminder days (`30,14,7,3,1`), the extension decision window, upload link and Slack channel.
2. **Read Filing Calendar** (Google Sheets) → **Find Due Filings** (Code) picks rows due for a reminder today and rows that need an extension decision. Filed and extended returns are skipped.
3. **Remind Client Today?** (If) → **Email Deadline Reminder** (Gmail) lists missing documents with the upload link → **Save Reminder Sent** (Google Sheets).
4. **Needs Extension Decision?** (If) → **Ask Preparer About Extension** (Slack, send and wait). **Extension Approved?** (If) → **Create Extension Task** (ClickUp). Either answer is saved by **Save Extension Decision** (Google Sheets).

**Filings tab columns:** `client`, `contactName`, `email`, `form`, `dueDate`, `status`, `docsComplete` (`yes`/`no`), `missingDocs`, `preparer`, `lastReminderDays`, `extensionDecision`.

## Setup (about 15 minutes)

1. **Deadline Settings** — set the sheet ID, reminder days, decision window, upload link, Slack channel and ClickUp list.
2. **Google Sheets** — connect an account on **Read Filing Calendar**, **Save Reminder Sent** and **Save Extension Decision**.
3. **Gmail** — connect an account on **Email Deadline Reminder**.
4. **Slack** — connect an account on **Ask Preparer About Extension**.
5. **ClickUp** — connect an account on **Create Extension Task**.
6. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **The preparer decides extensions.** The workflow only asks; filing Form 4868 or 7004 stays a professional's call.
- **Reminders follow the client's real gaps.** The email changes depending on whether documents are still missing.
- **No double sends.** `lastReminderDays` remembers which reminder already went out.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
