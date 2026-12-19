# AI Employee Onboarding Automation

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

A form-triggered onboarding workflow that takes new-hire details, generates a full set of personalized onboarding communications with an LLM (welcome email, manager notice, HR notice, IT access request, Slack announcements), attaches the company handbook and policy documents, and fans everything out to the new hire, their manager, HR, IT and the team Slack channels — while logging the hire to a tracking spreadsheet.

Built for HR teams who want new-hire day-one communications handled automatically and consistently, without a person manually copy-pasting the same onboarding checklist into six different messages.

## What it does

1. **Onboarding Form** (n8n Form Trigger) collects Full Name, Email Address, Role/Position, Department, Start Date, Direct Manager Name and Direct Manager Email.
2. **Store Form Data** (Code) adds your company name to the form data. Change it there once.
3. **Write All Messages** (LangChain Agent, backed by **Groq Model** on Groq's `openai/gpt-oss-120b`, with a **Structured Output Parser** enforcing a fixed JSON schema) generates all onboarding copy in one call: welcome email, manager notification, HR notification, IT access request, and Slack messages for the general and HR channels — each with its own subject/body and tone tailored to its audience.
4. **Download Handbook** and **Download Policy** (Google Drive) fetch the employee handbook and company policy documents by file ID, to be attached to the welcome email.
5. **Merge** combines the two downloaded files with the generated messages.
6. **Aggregate** (aggregate all item data, including binaries) consolidates everything into one item carrying both the generated text and the file attachments.
7. From there, the aggregated item fans out to seven parallel actions:
   - **Welcome Email → New Hire** (Gmail) sends the welcome email with handbook/policy attachments to the new hire's own email address.
   - **Notification Email → HR Team** (Gmail) sends the HR summary to `hr@example.com`.
   - **Notification Email → Manager** (Gmail) sends a notification email to the manager's address from the form.
   - **System Access Request → IT Team** (Gmail) sends the IT access request to the IT distribution address.
   - **Slack Intro → General Channel** (Slack) posts the friendly team announcement to the general channel.
   - **Add to Staff Sheet** (Google Sheets) logs the new hire's name, email, role, department, start date and manager to a tracking spreadsheet.
   - **Slack Note → HR** (Slack) posts a brief internal alert to the HR Slack channel.

## Setup (about 15 minutes)

1. **Groq** — add your Groq API key in **Groq Model**.
2. **Google Drive** — connect Google Drive OAuth2 in **Download Handbook** and **Download Policy**, and replace the hardcoded file IDs (`REPLACE_WITH_HANDBOOK_FILE_ID` and `REPLACE_WITH_POLICY_FILE_ID`) with your own handbook and policy document IDs.
3. **Gmail** — connect Gmail OAuth2 in all four Gmail nodes (**Welcome Email → New Hire**, **Notification Email → HR Team**, **Notification Email → Manager**, **System Access Request → IT Team**).
4. **Slack** — connect Slack OAuth2 in **Slack Intro → General Channel** (channel `all-general-all-department`, ID `REPLACE_WITH_SLACK_CHANNEL_ID`) and **Slack Note → HR** (channel `hr-team`, ID `REPLACE_WITH_SLACK_CHANNEL_ID`). Update both channel IDs for your workspace.
5. **Google Sheets** — connect Google Sheets OAuth2 in **Add to Staff Sheet** and point it at your own tracking spreadsheet (currently ID `REPLACE_WITH_SPREADSHEET_ID`).
6. **Recipient addresses** — replace `hr@example.com` and `it@example.com` with your HR and IT addresses. The manager's address comes from the form.
7. **Form login** — create a Basic Auth credential and select it on **Onboarding Form**, so only HR can open it.
8. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Error handling

- Each email, Slack message and sheet row tries up to three times. One that still fails never blocks the others.
- When all are done, **Collect Failures** and **Report Failed Steps** mark the run as failed, so your error workflow tells you what the new hire or a team did not get.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
