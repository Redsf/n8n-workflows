# Wire Fraud Guard for Closings

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Every email in your `closings` label is checked for wire fraud. Code checks whether the sender is a known party on the deal, whether the domain is a look-alike, and whether reply-to points elsewhere; Claude reads the text for changed instructions and pressure. High-risk emails are put on hold, the closing team is alerted, and buyer and seller are told to call a verified number. Every check is logged.

Built for title, escrow and real estate teams, where one spoofed 'updated wiring instructions' email can cost a buyer their down payment.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Closing Email Received** (Gmail Trigger, label `closings`) → **Guard Settings** (Set) holds your verified phone number, the hold label, sheet and channel.
2. **Read Email** (Set) keeps sender, reply-to, subject and body. **Read Deal Parties** (Google Sheets) loads every party on open deals once.
3. **Check Sender** (Code) matches the sender to a deal, spots look-alike domains (1-2 characters off a known party) and reply-to mismatches.
4. **Score Wire Risk** (Basic LLM Chain with **Claude Model** and **Risk Schema**) returns a score, level and reasons.
5. **Risk Level** (Switch):
   - High: **Put Email on Hold** (Gmail label), **Alert Closing Team** (Slack), **Clients on File?** (If) → **Warn Buyer and Seller** (Gmail).
   - Medium: **Flag for Review** (Slack).
   - Low: logged only.
6. **Log Check** (Google Sheets) records every email checked.

**Parties tab columns:** `dealId`, `name`, `role` (buyer, seller, lender, agent...), `email`.

## Setup (about 15 minutes)

1. **Guard Settings** — set your verified phone number, sheet ID, Slack channel and the ID of a Gmail label such as `WIRE HOLD`.
2. **Gmail** — filter closing mail into a `closings` label, then connect an account on **Closing Email Received**, **Put Email on Hold** and **Warn Buyer and Seller**.
3. **Google Sheets** — connect an account on **Read Deal Parties** and **Log Check**.
4. **Anthropic** — connect an account on **Claude Model**.
5. **Slack** — connect an account on **Alert Closing Team** and **Flag for Review**.
6. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Hard checks in code, judgement in Claude.** Domain look-alikes and unknown senders are facts, so code finds them; Claude reads intent.
- **The warning never repeats the suspect email.** Buyer and seller get your verified number, not a reply that could carry the fraudster's details.
- **Nothing is deleted.** Suspect emails get a hold label so the team can investigate and keep evidence.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
