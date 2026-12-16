# RMD and Life-Event Reminders

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Every weekday it checks client birthdays and accounts for planning milestones: 59½, Medicare at 65, the first RMD year, RMDs not yet taken in the fall, and life events your team logs. Claude writes the advisor a short Slack note and a client email, which is saved as a Gmail draft for the advisor to review.

Built for financial advisors who know these dates matter but track them in their heads or a spreadsheet nobody opens.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Weekdays 7 AM** (Schedule) → **Milestone Settings** (Set) holds the sheet, Slack channel and the RMD start age (73).
2. **Read Client Profiles** (Google Sheets) → **Find Milestones** (Code) works out ages 30 days ahead and checks RMD status on Oct 1, Nov 15 and Dec 1.
3. **Write Advisor Brief** (Basic LLM Chain with **Claude Model** and **Brief Schema**) writes the Slack note and a client email with no advice or amounts.
4. **Post to Advisor** (Slack) → **Create Email Draft** (Gmail draft, not sent) → **Log Reminder** (Google Sheets).

**Clients tab columns:** `client`, `email`, `dob`, `advisor`, `accountTypes` (e.g. `IRA, Roth IRA, taxable`), `rmdTakenYear`, `lifeEvent`, `lifeEventDate`.

## Setup (about 10 minutes)

1. **Milestone Settings** — set the sheet ID, Slack channel and check the RMD start age for your clients' birth years.
2. **Google Sheets** — connect an account on **Read Client Profiles** and **Log Reminder**.
3. **Anthropic** — connect an account on **Claude Model**.
4. **Slack** — connect an account on **Post to Advisor**.
5. **Gmail** — connect an account on **Create Email Draft**.
6. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Drafts, not sends.** Client emails from a regulated advisor should be reviewed, so they land in Gmail drafts.
- **Dates are computed, not guessed.** Ages and deadlines come from code; Claude only writes the words.
- **RMD age is a setting.** The rule has changed twice since 2019 and may change again.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
