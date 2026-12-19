# Finance Docs Q&A in Slack

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Invoices and statements emailed to a finance inbox are indexed automatically. Anyone in the finance Slack channel can then type `/finance` and a question, and Claude answers from those documents.

Built for finance teams who keep searching their inbox for "what did we pay this supplier last month?"

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. Two triggers, **New Finance Email** (Gmail Trigger, with attachments) and **Slack /finance Command** (Webhook), both feed **Finance Settings** (Set). It holds the Qdrant collection and allowed channel, and sets `entry`. Slack signs every command: **Read Raw Body**, **Work Out Signature** (Crypto) and **Really from Slack?** (If) check that signature first, and anyone else gets a 401.
2. **Route by Entry** (Switch):
   - **Store documents:** **Store in Qdrant** (Qdrant Vector Store, insert) with **Attachment Loader**, **Split into Chunks** and **Embeddings (Storing)**.
   - **Answer question:** **Finance Channel Only** (Filter) → **Tell Slack We Are On It** (Respond to Webhook) → **Skip Repeat Command** (Remove Duplicates) → **Search Finance Docs** (Qdrant, top matches) → **Gather Passages** (Aggregate) → **Answer from Documents** (Basic LLM Chain with **Claude Model**) → **Post Answer in Slack**.
3. The chain gets today's date, so it can work out what is overdue, and it says when a figure isn't in the documents.

## Sample result

From a test run with two sample Northwind Supplies invoices indexed. Question: "How much did we pay Northwind Supplies in October and is anything overdue?"

```
*October payments to Northwind Supplies Ltd*
• Invoice NW-2291 (GBP 1,240.00, dated 3 Oct 2026) shows "Paid 15 Oct 2026". This is the only October payment in the passages.
• Invoice NW-2310 (GBP 860.50, dated 24 Oct 2026) shows no payment.
*Overdue?*
• Probably yes, for NW-2310. Its terms are "30 days", so I calculated a due date of 23 Nov 2026. As of today (2026-11-27), that's 4 days past due.
```

## Setup (about 20 minutes)

1. **Gmail** — connect an account on **New Finance Email** and label finance emails `finance` (the trigger picks up PDF attachments with that label).
2. **Slack** — create a `/finance` slash command whose Request URL is the **Slack /finance Command** webhook URL; connect an account on **Post Answer in Slack**.
3. **Finance Settings** — set the Qdrant collection and the channel allowed to ask.
4. **Qdrant** — connect an account on **Store in Qdrant** and **Search Finance Docs**.
5. **Embeddings** — connect OpenAI on **Embeddings (Storing)** and **Embeddings (Search)**.
6. **Anthropic** — connect an account on **Claude Model**.
7. **Slack signing secret** — create a *Crypto* credential on **Work Out Signature** and paste the *Signing Secret* from your Slack app's *Basic Information* page into *Hmac Secret*.
8. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Replies inside 3 seconds.** Slack gets an instant acknowledgement; the answer follows as a message.
- **Channel-locked.** Only the finance channel can query finance documents.
- **Careful with money.** Answers quote the documents, show the date maths, and ask you to check when a payment might be recorded elsewhere.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
