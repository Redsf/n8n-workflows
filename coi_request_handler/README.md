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

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
