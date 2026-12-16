# Email Department Router

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Claude reads each new email in a shared inbox and forwards it to the right team (sales, support, billing or partnerships) with a one-line summary, archives spam, and flags urgent ones on Slack.

Built for small companies with one public inbox where messages wait until someone has time to sort them.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **New Shared Inbox Email** (Gmail Trigger, every 2 minutes) → **Routing Settings** (Set) holds each team's inbox and the urgent channel.
2. **Skip Automated Mail** (Code) drops newsletters, receipts and bounces.
3. **Classify Email with AI** (Basic LLM Chain with **Claude Model** and **Routing Schema**) returns the department, whether it's urgent (outages, security, legal threats, a customer about to leave) and a summary.
4. **Pick Team Inbox** (Set) looks up the team address. **Is it Spam?** (If):
   - Yes: **Archive Spam** (Gmail, removes it from the inbox).
   - No: **Forward to Team** (Gmail, with the summary on top and reply-to set to the sender) → **Urgent?** (If) → **Alert Team on Slack**.

## Sample result

From a test run with three emails:

| Email | Routed to | Urgent |
|---|---|---|
| "Our dashboard has been down for 2 hours" | support | yes, Slack alert |
| "Quote for 40 seats" | sales | no |
| "Rank #1 on Google guaranteed!!!" | archived as spam | no |

## Setup (about 10 minutes)

1. **Routing Settings** — put each team's address in `teams` (sales, support, billing, partnerships, other) and set the Slack channel for urgent mail.
2. **Gmail** — connect the shared inbox on the trigger, **Archive Spam** and **Forward to Team**.
3. **Anthropic** — connect an account on **Claude Model**.
4. **Slack** — connect an account on **Alert Team on Slack**.
5. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Teams answer the sender directly.** Forwards carry reply-to, so nothing bounces back through the shared inbox.
- **Routing table is data.** Add or change a team by editing one Settings field.
- **Urgency is narrow on purpose.** Only real emergencies ping Slack, so alerts stay trusted.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
