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

```mermaid
flowchart TD
    N0(["Weekdays 7 AM<br/><small>scheduleTrigger</small>"])
    N1["Milestone Settings<br/><small>set</small>"]
    N2["Read Client Profiles<br/><small>googleSheets</small>"]
    N3["Find Milestones<br/><small>code</small>"]
    N4["Write Advisor Brief<br/><small>chainLlm</small>"]
    N5["Claude Model<br/><small>lmChatAnthropic</small>"]
    N6["Brief Schema<br/><small>outputParserStructured</small>"]
    N7["Post to Advisor<br/><small>slack</small>"]
    N8["Create Email Draft<br/><small>gmail</small>"]
    N9["Log Reminder<br/><small>googleSheets</small>"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
    N4 --> N7
    N7 --> N8
    N8 --> N9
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
