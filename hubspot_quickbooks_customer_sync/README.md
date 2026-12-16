# HubSpot to QuickBooks Customer Sync

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Every hour it takes HubSpot contacts that became or changed as customers, matches them to QuickBooks by stored ID or email, creates the missing ones, updates changed names, phones and addresses, writes the QuickBooks ID back to HubSpot, and logs each change.

Built for small firms that win the client in HubSpot and bill them in QuickBooks, and are tired of typing every customer twice.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Every Hour** (Schedule) → **Sync Settings** (Set) holds the look-back window and log sheet.
2. **Get Changed Customers** (HubSpot) finds contacts with lifecycle stage `customer` modified in the last 70 minutes. **Get QuickBooks Customers** (QuickBooks) loads the customer list once.
3. **Match and Compare** (Code) matches on the stored `quickbooks_id`, then email, and lists which fields differ. Unchanged customers are marked skip.
4. **Route by Action** (Switch):
   - Create: **Create QuickBooks Customer** → **Save QuickBooks ID to HubSpot** (HubSpot), so the next run matches by ID.
   - Update: **Update QuickBooks Customer** (QuickBooks) changes only the fields HubSpot has filled in.
5. **Log Sync** (Google Sheets) records the action, email, QuickBooks ID and changed fields.

Create a single-line text property `quickbooks_id` on HubSpot contacts first.

## Setup (about 15 minutes)

1. **HubSpot** — create the `quickbooks_id` contact property, then connect a private app token on **Get Changed Customers** and **Save QuickBooks ID to HubSpot**.
2. **QuickBooks** — connect an account on **Get QuickBooks Customers**, **Create QuickBooks Customer** and **Update QuickBooks Customer**.
3. **Sync Settings** — set the log sheet ID.
4. **Google Sheets** — connect an account on **Log Sync** (tab `Sync Log`).
5. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **One direction on purpose.** HubSpot is the source for contact details and QuickBooks for money, so the sync never overwrites billing data.
- **Empty never wins.** A blank HubSpot field doesn't clear a filled one in QuickBooks.
- **ID first, email second.** Once linked, a customer can change their email without creating a duplicate.
- **The 70-minute window overlaps the hourly run**, so a missed run doesn't lose changes.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["Every Hour<br/><small>scheduleTrigger</small>"])
    N1["Sync Settings<br/><small>set</small>"]
    N2["Get Changed Customers<br/><small>hubspot</small>"]
    N3["Get QuickBooks Customers<br/><small>quickbooks</small>"]
    N4["Match and Compare<br/><small>code</small>"]
    N5{{"Route by Action<br/><small>switch</small>"}}
    N6["Create QuickBooks Customer<br/><small>quickbooks</small>"]
    N7["Save QuickBooks ID to HubSpot<br/><small>hubspot</small>"]
    N8["Update QuickBooks Customer<br/><small>quickbooks</small>"]
    N9["Log Sync<br/><small>googleSheets</small>"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
    N4 --> N5
    N5 -->|create| N6
    N5 -->|update| N8
    N6 --> N7
    N7 --> N9
    N8 --> N9

    class N0 trigger
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
