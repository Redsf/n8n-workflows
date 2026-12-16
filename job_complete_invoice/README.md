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
   - Yes: **Create Invoice** and **Email Invoice** (QuickBooks), **Log Invoice** (Google Sheets), **Post to Billing** (Slack).
   - No: **Flag Zero Invoice** (Slack).

## Sample request

```bash
curl -X POST https://YOUR-N8N/webhook/job-completed \
  -H "Content-Type: application/json" \
  -d '{"jobId":"4821","customerName":"Chris Patel","email":"chris@example.com","phone":"(619) 555-0188","lines":[{"description":"Spring cleanup, 2-person crew","qty":4,"rate":65},{"description":"Mulch installed (cu yd)","qty":3,"rate":95}]}'
```

## Setup (about 10 minutes)

1. **Invoice Settings** — set your default QuickBooks item ID, payment terms in days, Slack channel and sheet ID.
2. **QuickBooks** — connect an account on **Find Customer in QuickBooks**, **Create Customer**, **Create Invoice** and **Email Invoice**.
3. **Google Sheets** — connect an account on **Log Invoice** (tab `Invoices`).
4. **Slack** — connect an account on **Post to Billing** and **Flag Zero Invoice**.
5. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Totals are computed, not trusted.** The caller sends quantities and rates; the workflow does the maths so a typo in a total can't reach the customer.
- **No duplicate customers.** It looks the customer up by email before creating one.
- **Job ID becomes the invoice number** (`JOB-4821`), so the invoice and the job always match.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["Job Completed<br/><small>webhook</small>"])
    N1["Invoice Settings<br/><small>set</small>"]
    N2["Normalize Job<br/><small>set</small>"]
    N3{{"Valid Job?<br/><small>if</small>"}}
    N4(["Confirm Job<br/><small>respondToWebhook</small>"])
    N5(["Reject Invalid Job<br/><small>respondToWebhook</small>"])
    N6["Find Customer in QuickBooks<br/><small>quickbooks</small>"]
    N7{{"Customer Exists?<br/><small>if</small>"}}
    N8["Use Existing Customer<br/><small>set</small>"]
    N9["Create Customer<br/><small>quickbooks</small>"]
    N10["Build Invoice Lines<br/><small>code</small>"]
    N11{{"Has Amount?<br/><small>if</small>"}}
    N12["Create Invoice<br/><small>quickbooks</small>"]
    N13["Email Invoice<br/><small>quickbooks</small>"]
    N14["Log Invoice<br/><small>googleSheets</small>"]
    N15["Post to Billing<br/><small>slack</small>"]
    N16["Flag Zero Invoice<br/><small>slack</small>"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 -->|true| N4
    N3 -->|false| N5
    N4 --> N6
    N6 --> N7
    N7 -->|true| N8
    N7 -->|false| N9
    N8 --> N10
    N9 --> N10
    N10 --> N11
    N11 -->|true| N12
    N11 -->|false| N16
    N12 --> N13
    N13 --> N14
    N14 --> N15

    class N0,N4,N5 trigger
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
