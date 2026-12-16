# Zendesk Ticket Triage

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Every new Zendesk ticket is categorised, prioritised and mood-tagged by Claude. The ticket gets an internal note with a one-line summary and an editable draft reply, and urgent or angry tickets are escalated to Slack.

Built for support teams who spend the first minutes of every ticket working out what it is and how bad it is.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **New Zendesk Ticket** (Zendesk Trigger, status *new*) → **Not Triaged Yet** (Filter) skips tickets that already carry the `ai_triaged` tag → **Triage Settings** (Set) holds the product name, help centre URL and escalation channel.
2. **Triage Ticket with AI** (Basic LLM Chain with **Claude Model** and **Triage Schema**) returns category, priority, sentiment, a summary and a draft reply. Drafts point how-to questions to the help centre and never promise refunds, fixes or dates.
3. **Tag and Prioritise Ticket** (Zendesk) sets priority, adds `ai_triaged`, `cat_…` and `mood_…` tags, and posts a private note with the summary and draft.
4. **Urgent or Angry?** (If) → **Escalate on Slack**.

## Sample result

From a test run with a sample ticket ("EVERYTHING IS BROKEN - can't export invoices... If this isn't fixed today we're cancelling"):

```json
{ "category": "bug", "priority": "urgent", "sentiment": "angry",
  "summary": "Grace Kim reports that her whole team gets a 500 error when exporting invoices to CSV, the third occurrence this month, with month end tomorrow and a threat to cancel if it isn't resolved today." }
```

It was escalated on Slack; the draft reply apologised and asked for details without promising a fix time.

## Setup (about 10 minutes)

1. **Zendesk** — connect an API token credential on the trigger and **Tag and Prioritise Ticket**.
2. **Triage Settings** — set your product name, help centre URL and Slack channel.
3. **Anthropic** — connect an account on **Claude Model**.
4. **Slack** — connect an account on **Escalate on Slack**.
5. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Agents stay in charge.** The draft is a private note, never sent automatically.
- **Tags make it reportable.** Category and mood tags feed straight into Zendesk views.
- **Escalation is narrow.** Only urgent or angry tickets ping Slack.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
