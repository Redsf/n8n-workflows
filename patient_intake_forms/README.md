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

## Error handling

- The form answers are saved first. If the calendar entry cannot be read or updated after that, the front desk message says so, and the entry is left as it was.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
