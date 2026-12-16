# Patient Intake Before the Visit

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Two days before each new-patient appointment it emails an intake form link. Submitted forms are checked for missing insurance, medications or allergies, the insurance card photo is saved to Drive, answers go to the intake sheet, the calendar event is marked done, and the front desk gets a Slack note with no health details in it.

Built for dental, chiropractic, physio and small medical practices where new patients fill in clipboards in the waiting room.

> **HIPAA:** use this only with Google Workspace under a signed BAA, keep the sheet and Drive folder restricted to staff, and check your Slack plan before posting any patient detail. The workflow sends no patient data to an AI model and keeps health details out of Slack.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. Two triggers share one flow: **Daily 8 AM** (Schedule) and **Patient Intake Form** (Form). Both go to **Intake Settings** (Set), and **Which Trigger?** (Switch) routes them.
2. Sending: **Get Upcoming Appointments** (Google Calendar, two days out) → **Pick New Patients** (Code: 'New patient' events with a patient guest, intake not done) → **Email Intake Link** (Gmail) with the appointment reference.
3. Receiving: **Check Completeness** (Code) lists what's missing, with no AI. **Card Uploaded?** (If) → **Save Insurance Card** (Google Drive).
4. **Save Intake** (Google Sheets) → **Mark Intake Done** (Google Calendar) → **Tell Front Desk** (Slack: appointment reference and what to confirm, no health details).

## Setup (about 15 minutes)

1. **Intake Settings** — set the appointments calendar ID, sheet ID, insurance card folder ID, Slack channel and the form's production URL as the intake link.
2. **Google Calendar** — connect an account on **Get Upcoming Appointments** and **Mark Intake Done**.
3. **Gmail** — connect an account on **Email Intake Link**.
4. **Google Drive** and **Google Sheets** — connect accounts on **Save Insurance Card** and **Save Intake** (restricted to staff).
5. **Slack** — connect an account on **Tell Front Desk**.
6. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **No AI on patient data.** Completeness checks are plain code, so no health information leaves your Google account for a model.
- **Slack gets a reference, not a record.** The front desk sees the appointment ID and what to confirm; details stay in the sheet.
- **The calendar is the source.** Appointments come from your booking calendar and are marked done there, so nobody is emailed twice.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["Daily 8 AM<br/><small>scheduleTrigger</small>"])
    N1(["Patient Intake Form<br/><small>formTrigger</small>"])
    N2["Intake Settings<br/><small>set</small>"]
    N3{{"Which Trigger?<br/><small>switch</small>"}}
    N4["Get Upcoming Appointments<br/><small>googleCalendar</small>"]
    N5["Pick New Patients<br/><small>code</small>"]
    N6["Email Intake Link<br/><small>gmail</small>"]
    N7["Check Completeness<br/><small>code</small>"]
    N8{{"Card Uploaded?<br/><small>if</small>"}}
    N9["Save Insurance Card<br/><small>googleDrive</small>"]
    N10["Save Intake<br/><small>googleSheets</small>"]
    N11["Mark Intake Done<br/><small>googleCalendar</small>"]
    N12["Tell Front Desk<br/><small>slack</small>"]
    N13["Read Appointment<br/><small>googleCalendar</small>"]
    N0 --> N2
    N1 --> N2
    N2 --> N3
    N3 -->|send intake links| N4
    N3 -->|intake received| N7
    N4 --> N5
    N5 --> N6
    N7 --> N8
    N8 -->|true| N9
    N8 -->|false| N10
    N9 --> N10
    N10 --> N13
    N11 --> N12
    N13 --> N11

    class N0,N1 trigger
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
