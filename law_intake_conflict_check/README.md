# Client Intake with Conflict Check

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

A prospective client's intake is checked against every past client and adverse party in your conflict index using fuzzy name matching. No match: they get a booking link. A possible match: Claude explains it and an attorney clears or declines in Slack; declined clients get a careful non-engagement letter. Every intake is logged.

Built for small law firms that run conflict checks by eye in a spreadsheet, or forget to run them until after the consult.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Intake Submitted** (Webhook) receives the intake form, and **Intake Settings** (Set) holds the index sheet, Slack channel, booking link and match threshold.
2. **Normalize Intake** (Set) cleans the fields. **Valid Intake?** (If) sends bad data to **Reject Bad Data** (400). **Confirm Intake** (Respond to Webhook) answers right away.
3. **Read Conflict Index** (Google Sheets) → **Check Conflicts** (Code) compares the client and every opposing party with every name in the index (normalised, token overlap and edit distance).
4. **Possible Conflict?** (If):
   - No: **Send Next Steps** (Gmail) with the booking link.
   - Yes: **Explain Matches** (Basic LLM Chain with **Claude Model** and **Conflict Schema**) → **Attorney Clears Conflict** (Slack, send and wait) → **Cleared?** (If) → **Send Next Steps** or **Decline Representation** (Gmail).
5. **Log Intake** (Google Sheets) records the outcome.

## Sample request

```bash
curl -X POST https://YOUR-N8N/webhook/legal-intake \
  -H 'X-Webhook-Key: <your key>' \
  -H "Content-Type: application/json" \
  -d '{"name":"Dana Whitfield","email":"dana@example.com","matterType":"Landlord-tenant","summary":"Landlord kept my deposit","opposingParties":["Harbor View Properties LLC"]}'
```

**Conflict Index tab columns:** `name`, `role` (client, adverse party, related party), `matter`.

## Setup (about 10 minutes)

1. **Intake Settings** — set the sheet ID, Slack channel, booking link and match threshold (0.85 catches 'Harbor View Properties' vs 'Harborview Property').
2. **Google Sheets** — connect an account on **Read Conflict Index** and **Log Intake**.
3. **Anthropic** — connect an account on **Claude Model**.
4. **Slack** — connect an account on **Attorney Clears Conflict** and **Alert: Conflict Not Cleared**.
5. **Gmail** — connect an account on **Send Next Steps** and **Decline Representation**.
6. **Webhook key** — on **Intake Submitted**, create a *Header Auth* credential: name `X-Webhook-Key`, value a long random text. Send it as a header from your website server or form tool, never from code in the visitor's browser. If your tool cannot send headers, switch the node to *Basic Auth* and put the login in the address: `https://user:password@YOUR-N8N/webhook/...`. Calls without the key are refused.
7. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Matching is code, clearing is a lawyer.** Claude only explains likely matches; an attorney makes the call.
- **Matched both ways.** The new client and each opposing party are checked, because either side can create a conflict.
- **Careful decline wording.** The letter mentions time limits and a referral service, and gives no opinion on the case.
- **No confidential documents before engagement.** The next-steps email says so.

## Error handling

- **Attorney Clears Conflict** waits up to 2 days. If nobody answers, the person is *not* sent a decline: **Alert: Conflict Not Cleared** (Slack) asks the team to decide, and the log says `no answer from attorney`.
- **Skip Repeat Intake** (Remove Duplicates) drops a form that is sent twice.
- A failed step stops the run and your error workflow tells you which step it was and why.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
