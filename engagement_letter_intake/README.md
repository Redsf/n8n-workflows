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
  -H 'X-Webhook-Key: <your key>' \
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
7. **Webhook key** — on **New Engagement**, create a *Header Auth* credential: name `X-Webhook-Key`, value a long random text. Send it as a header from the tool that calls this webhook. If your tool cannot send headers, switch the node to *Basic Auth* and put the login in the address: `https://user:password@YOUR-N8N/webhook/...`. Calls without the key are refused.
8. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Click-to-accept, recorded.** The Accept button and its timestamp are logged. If your state or insurer needs a full e-signature, swap step 4 for your e-sign tool and keep the rest.
- **No work before acceptance.** HubSpot and the intake form only happen after the client agrees, so nobody starts an unpaid return.
- **Silence is a signal.** 14 days without a click goes to the partner instead of quietly expiring.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
