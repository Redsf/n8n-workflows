# Gmail Customer Support Agent

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

An AI support agent that reads each customer email, sorts it as a delivery question, refund request or general question, and replies in the same thread under your policies.

Built for small online shops that get the same order, delivery and refund questions every day.

## What it does

1. **Gmail Trigger** checks the inbox every minute for unread mail, without promotions, social and updates.
2. **Skip Automated Mail** (Code) drops newsletters, receipts, bounces and automatic replies, so two mailboxes can never answer each other forever. It passes on the full message text.
3. **AI Agent** (**Groq Chat Model**, `openai/gpt-oss-120b`) writes the reply. Its instructions contain a sample delivery policy (Austin only, 2 to 5 business days) and refund policy (size mismatch, within 3 days), and keeps replies under 50 words.
4. **Simple Memory** is keyed on the email thread, so follow-up questions keep their context.
5. **Send Reply** answers in the same thread, to the sender only.

Replies are sent without approval. If you would rather check them first, see [Inbox Triage with Slack Approval](../inbox_triage_slack_approval).

## Setup (about 10 minutes)

1. **Gmail** — connect an account on **Gmail Trigger** and **Send Reply**. Use a support inbox, not a personal one.
2. **Groq** — add your API key on **Groq Chat Model**.
3. **Your policies** — replace the sample business details in **AI Agent** with your own before you switch it on.
4. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Error handling

- A failed step stops the run and your error workflow tells you which step it was and why.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
