# Recall Reminders for Checkups

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Every weekday it works out each patient's recall date from their last visit. Two weeks before, they get an email with your booking link; a week after with no booking, a text; a month after, their name goes on the front desk call list. Booked patients drop out automatically.

Built for dental, optometry and vet practices where a quarter of patients drift off the 6-month recall schedule without anyone noticing.

> **Privacy:** messages say only 'checkup' and your practice name, no clinical details. Keep the sheet restricted to staff and under a BAA if you are a HIPAA covered entity.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Weekdays 10 AM** (Schedule) → **Recall Settings** (Set) holds the sheet, booking link, practice phone, SMS number and channel.
2. **Read Patient Recalls** (Google Sheets) → **Find Due Recalls** (Code) adds the recall months to the last visit and picks the next step for each patient who isn't booked.
3. **Route by Step** (Switch):
   - Step 1: **Email Recall** (Gmail).
   - Step 2: **Text Recall** (Twilio).
   - Step 3, or no email or phone: **Add to Call List** (Slack).
4. **Save Recall Step** (Google Sheets) records how far each patient has got.

**Recalls tab columns:** `name`, `email`, `phone`, `lastVisit`, `recallMonths`, `recallType`, `nextBooked`, `optOut`, `recallStep`, `lastRecallOn`. Clear `recallStep` and update `lastVisit` after each visit.

## Setup (about 10 minutes)

1. **Recall Settings** — set the sheet ID, booking link, practice phone, Twilio number and Slack channel.
2. **Google Sheets** — connect an account on **Read Patient Recalls** and **Save Recall Step**.
3. **Gmail** and **Twilio** — connect accounts on **Email Recall** and **Text Recall**.
4. **Slack** — connect an account on **Add to Call List**.
5. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Three gentle steps, then a person.** Email, text, then a phone call, which is how front desks already work.
- **Missing contact details fall through to the call list** instead of failing.
- **No AI here on purpose.** Short, fixed messages are safer for patient contact and cost nothing per send.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["Weekdays 10 AM<br/><small>scheduleTrigger</small>"])
    N1["Recall Settings<br/><small>set</small>"]
    N2["Read Patient Recalls<br/><small>googleSheets</small>"]
    N3["Find Due Recalls<br/><small>code</small>"]
    N4{{"Route by Step<br/><small>switch</small>"}}
    N5["Email Recall<br/><small>gmail</small>"]
    N6["Text Recall<br/><small>twilio</small>"]
    N7["Add to Call List<br/><small>slack</small>"]
    N8["Save Recall Step<br/><small>googleSheets</small>"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
    N4 -->|email| N5
    N4 -->|text| N6
    N4 -->|call list| N7
    N5 --> N8
    N6 --> N8
    N7 --> N8

    class N0 trigger
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
