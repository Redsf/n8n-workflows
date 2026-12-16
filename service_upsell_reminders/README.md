# Service Renewal and Upsell Reminders

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Every weekday it works out which customers have a service coming due from their last service date and interval. Claude writes a short reminder that can carry one optional upsell, it goes out by email and SMS, and the row is stamped so nobody is reminded twice for the same date.

Built for businesses with repeat services on a cycle: HVAC tune-ups, pest control, pool care, car servicing, window cleaning, annual inspections.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Weekdays 9 AM** (Schedule) → **Reminder Settings** (Set) holds the sheet, booking link, SMS number and how many days ahead to remind.
2. **Read Service Records** (Google Sheets) → **Find Services Coming Due** (Code) adds the interval to the last service date and keeps rows due within the window that aren't booked or already reminded.
3. **Write Reminder** (Basic LLM Chain with **Claude Model** and **Reminder Schema**) writes the email and SMS, with the upsell as an optional extra.
4. **Email Reminder** (Gmail) → **Has Phone?** (If) → **Text Reminder** (Twilio) → **Mark Reminded** (Google Sheets) records which due date was covered.

**Services tab columns:** `name`, `email`, `phone`, `service`, `lastServiceDate`, `intervalMonths`, `upsellOffer`, `notes`, `nextBooked`, `remindedFor`, `remindedOn`.

## Setup (about 10 minutes)

1. **Reminder Settings** — set the sheet ID, booking link, Twilio number and days before.
2. **Google Sheets** — connect an account on **Read Service Records** and **Mark Reminded**.
3. **Anthropic** — connect an account on **Claude Model**.
4. **Gmail** — connect an account on **Email Reminder**.
5. **Twilio** — connect an account on **Text Reminder**.
6. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **One reminder per due date.** `remindedFor` holds the date covered, so daily runs never double-send.
- **Upsells are per customer.** The offer lives on the row, so you can try different add-ons without editing the workflow.
- **Booked customers are left alone.** Anything in `nextBooked` stops the reminder.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["Weekdays 9 AM<br/><small>scheduleTrigger</small>"])
    N1["Reminder Settings<br/><small>set</small>"]
    N2["Read Service Records<br/><small>googleSheets</small>"]
    N3["Find Services Coming Due<br/><small>code</small>"]
    N4["Write Reminder<br/><small>chainLlm</small>"]
    N5["Claude Model<br/><small>lmChatAnthropic</small>"]
    N6["Reminder Schema<br/><small>outputParserStructured</small>"]
    N7["Email Reminder<br/><small>gmail</small>"]
    N8{{"Has Phone?<br/><small>if</small>"}}
    N9["Text Reminder<br/><small>twilio</small>"]
    N10["Mark Reminded<br/><small>googleSheets</small>"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
    N4 --> N7
    N7 --> N8
    N8 -->|true| N9
    N8 -->|false| N10
    N9 --> N10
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
