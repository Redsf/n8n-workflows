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
  -H 'X-Webhook-Key: <your key>' \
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
7. **Webhook key** — on **Client Offboarded**, create a *Header Auth* credential: name `X-Webhook-Key`, value a long random text. Send it as a header from the tool that calls this webhook. If your tool cannot send headers, switch the node to *Basic Auth* and put the login in the address: `https://user:password@YOUR-N8N/webhook/...`. Calls without the key are refused.
8. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Access removal stays human.** Every firm's apps differ, so the workflow posts a checklist instead of pretending to revoke logins it can't see.
- **Archive, don't delete.** Files move to an archive folder because most firms must keep client records for years.
- **Unknown clients are flagged.** A request that doesn't match the tracker goes to Slack instead of half-running.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
