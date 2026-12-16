# Change Order Approvals

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

A project manager fills in a change order form. It's numbered per job, the new contract total is worked out, a change order document is made from your template and shared with the client, and the client approves or declines from an email. Approval updates the job budget and tells the PM work can start; every decision is logged.

Built for contractors and remodelers who lose money on 'while you're here' work that was never signed off.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Change Order Form** (Form) → **Change Order Settings** (Set) holds the template, folder, sheet, channel and approval window.
2. **Read Job Budget** (Google Sheets) → **Number Change Order** (Code) makes `CO-003`, rounds the cost and works out the old and new totals.
3. **Copy CO Template** (Google Drive) → **Fill Change Order** (Google Docs) → **Share with Client** (Google Drive, view only).
4. **Client Approves Change** (Gmail, send and wait) waits up to 5 days. **Approved?** (If):
   - Approved: **Update Job Budget** (Google Sheets) and **Tell PM Approved** (Slack).
   - Declined or no answer: **Tell PM Declined** (Slack).
5. **Log Change Order** (Google Sheets) records both outcomes.

**Jobs tab columns:** `job`, `contractTotal`, `changeOrders`.

Template placeholders: `{{co_number}}`, `{{job}}`, `{{client}}`, `{{description}}`, `{{reason}}`, `{{cost}}`, `{{days}}`, `{{old_total}}`, `{{new_total}}`, `{{date}}`.

## Setup (about 15 minutes)

1. **Change Order Settings** — set the template doc ID, folder ID, sheet ID and Slack channel.
2. **Google Docs template** — add the placeholders above to your change order layout.
3. **Google Drive** and **Google Docs** — connect accounts on **Copy CO Template**, **Share with Client** and **Fill Change Order**.
4. **Gmail** — connect an account on **Client Approves Change**.
5. **Google Sheets** and **Slack** — connect accounts on **Read Job Budget**, **Update Job Budget**, **Log Change Order** and both PM messages.
6. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **No answer means no.** If the client doesn't approve in 5 days, the PM is told not to start.
- **Numbers per job.** Change orders count up per job, so `CO-003` always means the third change on that project.
- **The budget updates itself** only on approval, so the contract total in the sheet is always the signed one.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
