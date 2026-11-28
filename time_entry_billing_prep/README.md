# Time Entry Reminders and Billing Prep

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

At 5 PM every weekday, anyone with fewer than the minimum hours entered today gets a nudge. On the last business day of the month, it groups unbilled time by matter and Claude prepares a prebill: cleaner narratives, block-billing and vague-entry flags, hours untouched. Each prebill goes to the billing partner.

Built for law firms and other hourly practices that lose billable time to 'I'll enter it tomorrow' and lose write-offs to vague narratives.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Weekdays 5 PM** (Schedule) → **Billing Settings** (Set) holds the sheet, billing partner, minimum hours and whether today is the last business day.
2. **Read Time Entries** and **Read Team** (Google Sheets), once each.
3. **Check Hours** (Code) makes a reminder for each person under the minimum today and, on the last business day, one prebill per matter from unbilled entries.
4. **Route** (Switch):
   - Remind: **Remind to Enter Time** (Gmail).
   - Prebill: **Review Narratives** (Basic LLM Chain with **Claude Model** and **Prebill Schema**) → **Email Prebill to Partner** (Gmail).

**Time Entries tab:** `date`, `person`, `matter`, `hours`, `narrative`, `billed`. **Team tab:** `name`, `email`, `tracksTime`.

## Setup (about 10 minutes)

1. **Billing Settings** — set the sheet ID, billing partner email and minimum daily hours.
2. **Google Sheets** — connect an account on **Read Time Entries** and **Read Team**.
3. **Gmail** — connect an account on **Remind to Enter Time** and **Email Prebill to Partner**.
4. **Anthropic** — connect an account on **Claude Model**.
5. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Suggestions only.** The prebill is an email; the time sheet is never edited, so the record of what was entered stays intact.
- **Hours are never changed.** Claude rewrites words and flags issues, the numbers come from the sheet.
- **Same-day nudges** beat month-end reconstruction for accuracy.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["Weekdays 5 PM<br/><small>scheduleTrigger</small>"])
    N1["Billing Settings<br/><small>set</small>"]
    N2["Read Time Entries<br/><small>googleSheets</small>"]
    N3["Read Team<br/><small>googleSheets</small>"]
    N4["Check Hours<br/><small>code</small>"]
    N5{{"Route<br/><small>switch</small>"}}
    N6["Remind to Enter Time<br/><small>gmail</small>"]
    N7["Review Narratives<br/><small>chainLlm</small>"]
    N8["Claude Model<br/><small>lmChatAnthropic</small>"]
    N9["Prebill Schema<br/><small>outputParserStructured</small>"]
    N10["Email Prebill to Partner<br/><small>gmail</small>"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
    N4 --> N5
    N5 -->|remind| N6
    N5 -->|prebill| N7
    N7 --> N10
    N8 -.languageModel.-> N7
    N9 -.outputParser.-> N7

    class N0 trigger
    class N8,N9 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
