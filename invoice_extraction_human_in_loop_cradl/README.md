# Invoice Extraction with Human-in-the-Loop (Cradl AI)

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

A polling workflow that watches a Gmail inbox for invoice PDFs, extracts structured line-item data with Cradl AI, scores every extraction for completeness, blocks duplicates against the sheet already on record, and routes anything questionable to an approval prompt in Slack before a single row is written.

Built for finance/accounting teams who receive invoices by email and want line-item-level data in a spreadsheet — without manually retyping every PDF, and without a bad extraction silently landing in the ledger.

The human-in-the-loop step is a real gate in n8n: Slack's **sendAndWait** pauses the execution until a person clicks Approve or Send to Manual Entry. Only clean or approved invoices reach Google Sheets.

## What it does

1. **Gmail Trigger** polls every minute for unread messages matching `has:attachment subject:invoice`, downloading attachments.
2. **Filter & Flag Attachments** (code) inspects each message's binaries and sets a `hasPdf` flag, carrying `messageId`, `threadId`, `subject` and `from` forward.
3. **One Invoice at a Time** handles each email on its own, so an open question never mixes two invoices. **Has PDF?** branches on that flag.
   - **false** — **No Attachment Notice** tells the team on Slack, then falls through to **Mark as Read** so the every-minute poll stops re-fetching it.
   - **true** — extraction proceeds.
4. **Extract invoice details with AI** sends the PDF binary to a Cradl AI agent. Retries on failure.
5. **Validate & Score** (code) checks the extracted invoice for completeness and internal consistency — invoice number, vendor, currency, total, and whether the line amounts sum to the stated total — and emits `needsReview` plus a list of `issues`.
6. **Fetch Existing Invoice Numbers** reads the target sheet, and **Duplicate Check** (code) cross-references every invoice extracted this run against every `invoice_number` already recorded. 
7. **Already Recorded?** branches on `isDuplicate`.
   - **true** — **Skip Duplicate** ends that invoice's path and marks the mail read. Nothing is written.
   - **false** — continue to review.
8. **Needs Review?** branches on the score from step 5.
   - **false** (clean) — straight to **One Row per Line**.
   - **true** — **Request Approval (Slack)** posts vendor, invoice number, total and the detected issues to the AP channel and *waits* up to 2 days for a decision.
9. **Approved?** branches on the reviewer's answer.
   - **Approve** — the invoice continues to **One Row per Line**.
   - **Send to Manual Entry**, or no answer in 2 days — **Notify Manual Entry Needed** posts to Slack and the run ends at **Mark as Read**. Nothing is written.
10. **One Row per Line** (Code) makes one row per invoice line, each with the invoice number, vendor, currency and total.
11. **Add invoice line to Google Sheets** appends each line as a row, then **Label as Recorded** applies your label and **Mark as Read** closes out the message.

## Sample input

There is no webhook — the trigger is Gmail polling, so the "input" is an email with a PDF attachment and "invoice" in the subject:

```
From: vendor@supplier.com
To: invoices@mycompany.com
Subject: Invoice #4471 - March services
Attachment: invoice_4471.pdf
```

The Cradl AI output that feeds validation and the sheet looks roughly like:

```json
{
  "body": {
    "output": {
      "invoice_number": "4471",
      "vendor_name": "Acme Supplier Co.",
      "currency": "USD",
      "invoice_total": 3000.00,
      "invoice_date": "2026-03-01",
      "invoice_lines": [
        { "description": "Consulting - March", "quantity": 1, "unit_price": 2500.00, "amount": 2500.00 },
        { "description": "Support retainer", "quantity": 1, "unit_price": 500.00, "amount": 500.00 }
      ]
    }
  }
}
```

> The field paths in **Validate & Score** and **Duplicate Check** assume this shape. Verify it against a real execution of your own agent and adjust the paths if your schema differs — both code nodes flag this in their comments.

## Setup (about 30 minutes)

1. **Cradl AI** — [create an account](https://rc.app.cradl.ai/login?redirect=signup&template=n8n%2Finvoices-gmail-to-sheets.json), define an invoice extraction agent, then add the credential to **Extract invoice details with AI** and replace the hardcoded `agentId` with your own.
2. **Gmail** — connect an OAuth credential to **Gmail Trigger**, **Label as Recorded** and **Mark as Read**. Adjust the search filter (`has:attachment subject:invoice`) to match your inbox conventions.
3. **Label as Recorded** ships with an empty `labelIds` — pick the label you want applied, or the node will no-op.
4. **Google Sheets** — connect credentials and select the spreadsheet and tab on **both** **Fetch Existing Invoice Numbers** and **Add invoice line to Google Sheets**. They ship as `SELECT YOUR INVOICE SHEET` / `SELECT YOUR TAB` placeholders and must point at the same sheet for duplicate detection to work.
5. **Duplicate Check** assumes the sheet has a column literally named `invoice_number`. Update the key in the code node if your header differs.
6. **Slack** — connect an account and choose your AP channel on **Request Approval (Slack)**, **No Attachment Notice** and **Notify Manual Entry Needed**, plus an alerts channel on **Notify Failure**.
7. Since the trigger polls every minute, watch Gmail API quota on a high-volume mailbox.

## Error handling

**Extract invoice details with AI** retries on failure. A separate **On Workflow Error** error trigger catches any unhandled failure in the run and posts the error message to Slack via **Notify Failure**.

Worth knowing before running this unattended:

- **Approval steps hold the execution open.** `sendAndWait` on **Request Approval (Slack)** pauses that execution for up to 2 days. After that **Notify Manual Entry Needed** posts the invoice to Slack and the next invoice is handled. Change the time under *Limit Wait Time* on that step.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
