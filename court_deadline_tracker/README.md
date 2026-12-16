# Court and Filing Deadline Tracker

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Every weekday morning it reads your deadline sheet. Deadlines given as 'N days after a trigger date' are computed and rolled past weekends and court holidays; new deadlines go on the docket calendar with week-before and day-before reminders; attorneys get emails at 14, 7, 3, 1 and 0 days; overdue items go to the docketing channel.

Built for small litigation practices whose docket lives in one person's spreadsheet and memory.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Weekdays 7 AM** (Schedule) → **Docket Settings** (Set) holds the sheet, docket calendar, reminder days and your court holiday list.
2. **Read Deadlines** (Google Sheets) → **Plan Deadlines** (Code) computes missing due dates from trigger date + days, rolls them to the next court day, and outputs calendar, remind or overdue actions.
3. **Route by Action** (Switch):
   - Calendar: **Add to Docket Calendar** (Google Calendar, all-day, attorney invited, with reminders) → **Mark Calendared** (Google Sheets).
   - Remind: **Remind Attorney** (Gmail) → **Save Reminder** (Google Sheets).
   - Overdue: **Escalate Overdue** (Slack).

**Deadlines tab columns:** `matter`, `deadline`, `dueDate` or `triggerDate` + `days`, `rule`, `attorney`, `attorneyEmail`, `calendared`, `lastReminder`, `status`.

## Setup (about 15 minutes)

1. **Docket Settings** — set the sheet ID, docket calendar ID, Slack channel, reminder days, and replace the holiday list with your court's.
2. **Google Sheets** — connect an account on **Read Deadlines**, **Mark Calendared** and **Save Reminder**.
3. **Google Calendar** — connect an account on **Add to Docket Calendar**.
4. **Gmail** and **Slack** — connect accounts on **Remind Attorney** and **Escalate Overdue**.
5. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **A helper, not a rules engine.** Computed dates use a simple calendar-day count with weekend and holiday roll-forward, and the calendar entry says to verify against the rule. Courts have their own counting rules.
- **Holidays are a setting**, because every court's list differs.
- **Overdue is loud.** It goes to a shared channel, not just the attorney's inbox.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["Weekdays 7 AM<br/><small>scheduleTrigger</small>"])
    N1["Docket Settings<br/><small>set</small>"]
    N2["Read Deadlines<br/><small>googleSheets</small>"]
    N3["Plan Deadlines<br/><small>code</small>"]
    N4{{"Route by Action<br/><small>switch</small>"}}
    N5["Add to Docket Calendar<br/><small>googleCalendar</small>"]
    N6["Mark Calendared<br/><small>googleSheets</small>"]
    N7["Remind Attorney<br/><small>gmail</small>"]
    N8["Save Reminder<br/><small>googleSheets</small>"]
    N9["Escalate Overdue<br/><small>slack</small>"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
    N4 -->|calendar| N5
    N4 -->|remind| N7
    N4 -->|overdue| N9
    N5 --> N6
    N7 --> N8

    class N0 trigger
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
