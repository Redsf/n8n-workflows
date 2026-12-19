# Invoice on Job Complete

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

When a job is marked complete, it finds or creates the customer in QuickBooks, builds the invoice from the job's lines, emails it from QuickBooks, logs it to a sheet and tells the billing channel. A $0 job is flagged instead of invoiced.

Built for home-service, trades and agency teams where invoices go out days late because someone has to retype the job. It feeds [Unpaid Invoice Chaser](../unpaid_invoice_chaser), which follows up once the invoice is overdue.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Job Completed** (Webhook) receives the job from your field app or project tool, and **Invoice Settings** (Set) holds the default QuickBooks item, payment terms and channel.
2. **Normalize Job** (Set) cleans the fields. **Valid Job?** (If) needs a job ID, a valid email and at least one line, sending bad data to **Reject Invalid Job** (400). **Confirm Job** (Respond to Webhook) answers right away.
3. **Find Customer in QuickBooks** (QuickBooks) searches by email. **Customer Exists?** (If) uses the match through **Use Existing Customer** (Set) or makes one with **Create Customer** (QuickBooks).
4. **Build Invoice Lines** (Code) works out quantities, amounts, total and due date. **Has Amount?** (If):
   - Yes: **Skip Repeat Job** (Remove Duplicates) makes sure a job ID is invoiced once, then **Create Invoice** and **Email Invoice** (QuickBooks), **Log Invoice** (Google Sheets), **Post to Billing** (Slack).
   - No: **Flag Zero Invoice** (Slack).

## Sample request

```bash
curl -X POST https://YOUR-N8N/webhook/job-completed \
  -H 'X-Webhook-Key: <your key>' \
  -H "Content-Type: application/json" \
  -d '{"jobId":"4821","customerName":"Chris Patel","email":"chris@example.com","phone":"(619) 555-0188","lines":[{"description":"Spring cleanup, 2-person crew","qty":4,"rate":65},{"description":"Mulch installed (cu yd)","qty":3,"rate":95}]}'
```

## Setup (about 10 minutes)

1. **Invoice Settings** — set your default QuickBooks item ID, payment terms in days, Slack channel and sheet ID.
2. **QuickBooks** — connect an account on **Find Customer in QuickBooks**, **Create Customer**, **Create Invoice** and **Email Invoice**.
3. **Google Sheets** — connect an account on **Log Invoice** (tab `Invoices`).
4. **Slack** — connect an account on **Post to Billing** and **Flag Zero Invoice**.
5. **Webhook key** — on **Job Completed**, create a *Header Auth* credential: name `X-Webhook-Key`, value a long random text. Send it as a header from the tool that calls this webhook. If your tool cannot send headers, switch the node to *Basic Auth* and put the login in the address: `https://user:password@YOUR-N8N/webhook/...`. Calls without the key are refused.
6. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Totals are computed, not trusted.** The caller sends quantities and rates; the workflow does the maths so a typo in a total can't reach the customer.
- **No duplicate customers.** It looks the customer up by email before creating one.
- **Job ID becomes the invoice number** (`JOB-4821`), so the invoice and the job always match.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
