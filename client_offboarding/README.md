# Client Offboarding

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

When a client leaves, it archives their Drive folder, marks them as a former client in HubSpot, sends a thank-you email with an exit survey, and posts an access-removal checklist for the team in Slack. The tracker row is closed out.

Built for accounting, bookkeeping and agency teams where a lost client otherwise leaves open folders, live portal logins and no feedback. Pairs with [Client Onboarding Kickoff](../client_onboarding_kickoff), which uses the same tracker sheet.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Client Offboarded** (Webhook) receives the client from your CRM or a form, and **Offboarding Settings** (Set) holds the archive folder, survey link, Slack channel and the list of apps to revoke.
2. **Normalize Client** (Set) cleans the fields. **Valid Client?** (If) needs a name and valid email, sending bad data to **Reject Bad Data** (400). **Confirm Offboarding** (Respond to Webhook) answers right away.
3. **Find Client in Tracker** (Google Sheets) looks the client up by email. **Found Client?** (If):
   - Found: **Archive Client Folder** (Google Drive) moves the folder, **Mark Former Client** (HubSpot) changes the lifecycle stage, **Send Goodbye and Survey** (Gmail) thanks them, **Post Access Checklist** (Slack) lists every app to remove them from, and **Mark Offboarded** (Google Sheets) closes the row.
   - Not found: **Flag Unknown Client** (Slack) asks for a manual offboard.

## Sample request

```bash
curl -X POST https://YOUR-N8N/webhook/client-offboarding \
  -H "Content-Type: application/json" \
  -d '{"clientName":"Northwind Dental","email":"office@northwind.example","reason":"Moved to in-house bookkeeper","lastDay":"2026-12-31"}'
```

## Setup (about 10 minutes)

1. **Offboarding Settings** — set the sheet ID, archive folder ID, survey link, Slack channel and your list of apps to revoke.
2. **Google Sheets** — connect an account on **Find Client in Tracker** and **Mark Offboarded** (tab `Clients` with `email`, `contactName`, `folderId`, `status`).
3. **Google Drive** — connect an account on **Archive Client Folder**.
4. **HubSpot** — connect a private app token on **Mark Former Client**.
5. **Gmail** — connect an account on **Send Goodbye and Survey**.
6. **Slack** — connect an account on **Post Access Checklist** and **Flag Unknown Client**.
7. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Access removal stays human.** Every firm's apps differ, so the workflow posts a checklist instead of pretending to revoke logins it can't see.
- **Archive, don't delete.** Files move to an archive folder because most firms must keep client records for years.
- **Unknown clients are flagged.** A request that doesn't match the tracker goes to Slack instead of half-running.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["Client Offboarded<br/><small>webhook</small>"])
    N1["Offboarding Settings<br/><small>set</small>"]
    N2["Normalize Client<br/><small>set</small>"]
    N3{{"Valid Client?<br/><small>if</small>"}}
    N4(["Confirm Offboarding<br/><small>respondToWebhook</small>"])
    N5(["Reject Bad Data<br/><small>respondToWebhook</small>"])
    N6["Find Client in Tracker<br/><small>googleSheets</small>"]
    N7{{"Found Client?<br/><small>if</small>"}}
    N8["Archive Client Folder<br/><small>googleDrive</small>"]
    N9["Mark Former Client<br/><small>hubspot</small>"]
    N10["Send Goodbye and Survey<br/><small>gmail</small>"]
    N11["Post Access Checklist<br/><small>slack</small>"]
    N12["Mark Offboarded<br/><small>googleSheets</small>"]
    N13["Flag Unknown Client<br/><small>slack</small>"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 -->|true| N4
    N3 -->|false| N5
    N4 --> N6
    N6 --> N7
    N7 -->|true| N8
    N7 -->|false| N13
    N8 --> N9
    N9 --> N10
    N10 --> N11
    N11 --> N12

    class N0,N4,N5 trigger
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
