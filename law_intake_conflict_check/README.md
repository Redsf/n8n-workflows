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
  -H "Content-Type: application/json" \
  -d '{"name":"Dana Whitfield","email":"dana@example.com","matterType":"Landlord-tenant","summary":"Landlord kept my deposit","opposingParties":["Harbor View Properties LLC"]}'
```

**Conflict Index tab columns:** `name`, `role` (client, adverse party, related party), `matter`.

## Setup (about 10 minutes)

1. **Intake Settings** — set the sheet ID, Slack channel, booking link and match threshold (0.85 catches 'Harbor View Properties' vs 'Harborview Property').
2. **Google Sheets** — connect an account on **Read Conflict Index** and **Log Intake**.
3. **Anthropic** — connect an account on **Claude Model**.
4. **Slack** — connect an account on **Attorney Clears Conflict**.
5. **Gmail** — connect an account on **Send Next Steps** and **Decline Representation**.
6. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Matching is code, clearing is a lawyer.** Claude only explains likely matches; an attorney makes the call.
- **Matched both ways.** The new client and each opposing party are checked, because either side can create a conflict.
- **Careful decline wording.** The letter mentions time limits and a referral service, and gives no opinion on the case.
- **No confidential documents before engagement.** The next-steps email says so.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["Intake Submitted<br/><small>webhook</small>"])
    N1["Intake Settings<br/><small>set</small>"]
    N2["Normalize Intake<br/><small>set</small>"]
    N3{{"Valid Intake?<br/><small>if</small>"}}
    N4(["Confirm Intake<br/><small>respondToWebhook</small>"])
    N5(["Reject Bad Data<br/><small>respondToWebhook</small>"])
    N6["Read Conflict Index<br/><small>googleSheets</small>"]
    N7["Check Conflicts<br/><small>code</small>"]
    N8{{"Possible Conflict?<br/><small>if</small>"}}
    N9["Explain Matches<br/><small>chainLlm</small>"]
    N10["Claude Model<br/><small>lmChatAnthropic</small>"]
    N11["Conflict Schema<br/><small>outputParserStructured</small>"]
    N12["Attorney Clears Conflict<br/><small>slack</small>"]
    N13{{"Cleared?<br/><small>if</small>"}}
    N14["Decline Representation<br/><small>gmail</small>"]
    N15["Send Next Steps<br/><small>gmail</small>"]
    N16["Log Intake<br/><small>googleSheets</small>"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 -->|true| N4
    N3 -->|false| N5
    N4 --> N6
    N6 --> N7
    N7 --> N8
    N8 -->|true| N9
    N8 -->|false| N15
    N9 --> N12
    N12 --> N13
    N13 -->|true| N15
    N13 -->|false| N14
    N15 --> N16
    N14 --> N16
    N10 -.languageModel.-> N9
    N11 -.outputParser.-> N9

    class N0,N4,N5 trigger
    class N10,N11 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
