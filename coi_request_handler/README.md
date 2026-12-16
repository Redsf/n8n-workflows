# Certificate of Insurance Requests

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

When a certificate of insurance request lands in the `coi-requests` label, Claude pulls out the holder, project and endorsements asked for, the coverage comes from your policy sheet, and a certificate is drafted from your template. A CSR approves it in Slack, then it's replied to the requester as a PDF and logged.

Built for commercial insurance agencies where CSRs spend hours a week retyping COIs for contractors' general contractors and landlords.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **COI Request Email** (Gmail Trigger, label `coi-requests`) → **COI Settings** (Set) holds the template, folder, sheet and channel.
2. **Read Request Email** (Set) keeps sender, subject and body. **Find Insured Policy** (Google Sheets) looks up the insured by the sender's email.
3. **Extract Request Details** (Basic LLM Chain with **Claude Model** and **COI Schema**) returns holder, address, project, additional insured, waiver, needed-by date and anything missing.
4. **Build Certificate Data** (Code) adds coverage lines from the sheet. **Ready to Draft?** (If) sends gaps to **Ask CSR to Handle** (Slack).
5. **Copy COI Template** (Google Drive) → **Fill Certificate** (Google Docs) → **CSR Approves Certificate** (Slack, send and wait). **Approved?** (If):
   - Approved: **Export Certificate PDF** (Google Drive) → **Reply with Certificate** (Gmail, PDF attached) → **Log Certificate** (Google Sheets).
   - Held: **Ask CSR to Handle** (Slack).

**Policies tab columns:** `contactEmail`, `insuredName`, `policyNumbers`, `coverageSummary`, `expiry`.

Template placeholders: `{{insured}}`, `{{holder_name}}`, `{{holder_address}}`, `{{coverage}}`, `{{policy_numbers}}`, `{{expiry}}`, `{{description}}`, `{{date}}`.

## Setup (about 20 minutes)

1. **COI Settings** — set the template doc ID, output folder ID, sheet ID and Slack channel.
2. **Gmail** — create the `coi-requests` label (filter requests into it), then connect an account on **COI Request Email** and **Reply with Certificate**.
3. **Google Docs template** — build your certificate layout with the placeholders above.
4. **Google Sheets** — connect an account on **Find Insured Policy** and **Log Certificate**.
5. **Anthropic** — connect an account on **Claude Model**.
6. **Google Drive** and **Google Docs** — connect accounts on **Copy COI Template**, **Export Certificate PDF** and **Fill Certificate**.
7. **Slack** — connect an account on **CSR Approves Certificate** and **Ask CSR to Handle**.
8. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Coverage never comes from the email.** Limits and policy numbers are read from your sheet; Claude only reads who the holder is and what they asked for.
- **A licensed person approves every certificate.** Endorsements like additional insured must exist on the policy, so a CSR checks before anything is sent.
- **Unknown senders stop early.** No policy on file means a CSR handles it, so certificates never go to strangers.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["COI Request Email<br/><small>gmailTrigger</small>"])
    N1["COI Settings<br/><small>set</small>"]
    N2["Read Request Email<br/><small>set</small>"]
    N3["Find Insured Policy<br/><small>googleSheets</small>"]
    N4["Extract Request Details<br/><small>chainLlm</small>"]
    N5["Claude Model<br/><small>lmChatAnthropic</small>"]
    N6["COI Schema<br/><small>outputParserStructured</small>"]
    N7["Build Certificate Data<br/><small>code</small>"]
    N8{{"Ready to Draft?<br/><small>if</small>"}}
    N9["Copy COI Template<br/><small>googleDrive</small>"]
    N10["Fill Certificate<br/><small>googleDocs</small>"]
    N11["CSR Approves Certificate<br/><small>slack</small>"]
    N12{{"Approved?<br/><small>if</small>"}}
    N13["Export Certificate PDF<br/><small>googleDrive</small>"]
    N14["Reply with Certificate<br/><small>gmail</small>"]
    N15["Log Certificate<br/><small>googleSheets</small>"]
    N16["Ask CSR to Handle<br/><small>slack</small>"]
    N17["One Request at a Time<br/><small>splitInBatches</small>"]
    N0 --> N1
    N1 --> N2
    N2 --> N17
    N3 --> N4
    N4 --> N7
    N7 --> N8
    N8 -->|true| N9
    N8 -->|false| N16
    N9 --> N10
    N10 --> N11
    N11 --> N12
    N12 -->|true| N13
    N12 -->|false| N16
    N13 --> N14
    N14 --> N15
    N17 -->|loop| N3
    N15 --> N17
    N16 --> N17
    N5 -.languageModel.-> N4
    N6 -.outputParser.-> N4

    class N0 trigger
    class N5,N6 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
