# Inbox Triage with Slack Approval

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Claude reads each real email in your inbox, writes a short summary and a draft reply, and asks you in Slack before anything is sent. You approve with one tap, or say you'll handle it yourself.

Built for owners and managers who live in Slack and want email handled without giving an AI permission to send on its own.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **New Inbox Email** (Gmail Trigger, every 5 minutes) fetches unread inbox mail, excluding promotions, social and updates, and **Inbox Settings** (Set) holds your review channel and sign-off.
2. **Skip Automated Mail** (Code) drops newsletters, receipts and no-reply senders using the sender and mail headers.
3. **Summarise and Draft with AI** (Basic LLM Chain with **Claude Model** and **Triage Schema**) returns a summary, whether a reply is needed, urgency and a draft. Drafts never agree to prices, dates, refunds or contracts.
4. **Needs a Reply?** (If)
   - Yes: **Approve Reply** (Slack, waits up to 24 hours) → **Approved?** (If) → **Send Reply** (Gmail, in thread), or **Note Reply on Hold** (Slack) if you'll answer yourself.
   - No: **Post FYI Summary** (Slack).

## Sample result

From a test run with one customer email and one newsletter (the newsletter was skipped):

```json
{ "summary": "Maria Lopez asks whether you can cater an office lunch for about 40 people on 12 December, with vegetarian options, and wants a rough idea of the cost.",
  "needsReply": true, "urgency": "this_week" }
```

## Setup (about 10 minutes)

1. **Inbox Settings** — set the review channel (use a private one) and your sign-off.
2. **Gmail** — connect an account on the trigger and **Send Reply**. Adjust the search query if you only want certain labels.
3. **Slack** — connect an account on **Approve Reply**, **Note Reply on Hold** and **Post FYI Summary**.
4. **Anthropic** — connect an account on **Claude Model**.
5. **Error handling:** import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Nothing sends without a tap.** The AI drafts; you decide.
- **No AI on newsletters.** Automated mail is filtered in code first.
- **No promises in drafts.** Money, dates and commitments are always left for you.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
