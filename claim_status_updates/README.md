# Claim Status Updates

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Every two hours during business days it checks your claims sheet. When a claim's status changes, or nothing has happened for a week, Claude explains the status in plain words and the client gets an email and a text. The sheet remembers what each client was last told.

Built for insurance agencies whose phones ring all day with 'any news on my claim?'.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Every 2 Hours** (Schedule, weekdays 8-6) → **Claim Settings** (Set) holds the sheet, SMS number and the quiet-days check-in.
2. **Read Open Claims** (Google Sheets) → **Find Claims to Update** (Code) keeps claims whose status changed or that have been quiet for 7 days.
3. **Write Client Update** (Basic LLM Chain with **Claude Model** and **Update Schema**) explains the status and next step without promising outcomes.
4. **Email Client** (Gmail) → **Has Phone?** (If) → **Text Client** (Twilio) → **Save Notified Status** (Google Sheets).

**Claims tab columns:** `claimNumber`, `client`, `email`, `phone`, `carrier`, `status`, `nextStep`, `adjuster`, `lastNotifiedStatus`, `lastNotifiedOn`.

## Setup (about 10 minutes)

1. **Claim Settings** — set the sheet ID, Twilio number and quiet days.
2. **Google Sheets** — connect an account on **Read Open Claims** and **Save Notified Status**.
3. **Anthropic** — connect an account on **Claude Model**.
4. **Gmail** and **Twilio** — connect accounts on **Email Client** and **Text Client**.
5. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Status is the trigger.** Your team only updates one cell; the client message follows.
- **Silence gets a check-in.** A week with no news still gets a short 'we're on it', which is what stops the calls.
- **No promises.** The prompt forbids payment amounts or dates that aren't in the sheet.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
