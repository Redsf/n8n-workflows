# Engagement Letter and Intake

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

For each new client or tax season it fills your engagement letter template, shares it with the client, and emails an Accept button. Once they accept, the client is saved in HubSpot, the intake form goes out and the acceptance is logged with a timestamp. No reply in 14 days, or a 'questions' click, goes to the partner.

Built for CPA and bookkeeping firms that start tax season chasing signatures before any work can begin. It hands off to [Missing Document Chaser](../missing_document_chaser) once the intake form is out.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **New Engagement** (Webhook) receives the client from your CRM or a form, and **Engagement Settings** (Set) holds the template, folder, intake link, partner name and tax year.
2. **Normalize Client** (Set) cleans the fields. **Valid Client?** (If) needs a name, valid email and fee, sending bad data to **Reject Bad Data** (400). **Confirm Engagement** (Respond to Webhook) answers right away.
3. **Copy Letter Template** (Google Drive) → **Fill Letter** (Google Docs) replaces the placeholders → **Share Letter with Client** (Google Drive) gives the client comment access.
4. **Ask Client to Accept** (Gmail, send and wait) emails the letter link with Accept and Questions buttons and waits up to 14 days. **Accepted?** (If):
   - Accepted: **Save Client to HubSpot** (HubSpot), **Send Intake Form** (Gmail), **Log Acceptance** (Google Sheets).
   - Not accepted: **Alert Partner** (Slack) with the letter link.

## Sample request

```bash
curl -X POST https://YOUR-N8N/webhook/new-engagement \
  -H "Content-Type: application/json" \
  -d '{"clientName":"Jordan Lee","email":"jordan@example.com","service":"Individual tax return (Form 1040) with Schedule C","fee":850,"entityType":"Individual"}'
```

Template placeholders: `{{client_name}}`, `{{service}}`, `{{fee}}`, `{{tax_year}}`, `{{entity_type}}`, `{{date}}`.

## Setup (about 15 minutes)

1. **Engagement Settings** — set the template doc ID, letters folder ID, intake form link, partner name, Slack channel and sheet ID.
2. **Google Docs template** — add the placeholders above to your engagement letter.
3. **Google Drive** and **Google Docs** — connect accounts on **Copy Letter Template**, **Share Letter with Client** and **Fill Letter**.
4. **Gmail** — connect an account on **Ask Client to Accept** and **Send Intake Form**.
5. **HubSpot** — connect a private app token on **Save Client to HubSpot**.
6. **Google Sheets** and **Slack** — connect accounts on **Log Acceptance** and **Alert Partner**.
7. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Click-to-accept, recorded.** The Accept button and its timestamp are logged. If your state or insurer needs a full e-signature, swap step 4 for your e-sign tool and keep the rest.
- **No work before acceptance.** HubSpot and the intake form only happen after the client agrees, so nobody starts an unpaid return.
- **Silence is a signal.** 14 days without a click goes to the partner instead of quietly expiring.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["New Engagement<br/><small>webhook</small>"])
    N1["Engagement Settings<br/><small>set</small>"]
    N2["Normalize Client<br/><small>set</small>"]
    N3{{"Valid Client?<br/><small>if</small>"}}
    N4(["Confirm Engagement<br/><small>respondToWebhook</small>"])
    N5(["Reject Bad Data<br/><small>respondToWebhook</small>"])
    N6["Copy Letter Template<br/><small>googleDrive</small>"]
    N7["Fill Letter<br/><small>googleDocs</small>"]
    N8["Share Letter with Client<br/><small>googleDrive</small>"]
    N9["Ask Client to Accept<br/><small>gmail</small>"]
    N10{{"Accepted?<br/><small>if</small>"}}
    N11["Save Client to HubSpot<br/><small>hubspot</small>"]
    N12["Send Intake Form<br/><small>gmail</small>"]
    N13["Log Acceptance<br/><small>googleSheets</small>"]
    N14["Alert Partner<br/><small>slack</small>"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 -->|true| N4
    N3 -->|false| N5
    N4 --> N6
    N6 --> N7
    N7 --> N8
    N8 --> N9
    N9 --> N10
    N10 -->|true| N11
    N10 -->|false| N14
    N11 --> N12
    N12 --> N13

    class N0,N4,N5 trigger
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
