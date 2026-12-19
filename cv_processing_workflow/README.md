# AI-Screened CV Intake Pipeline

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Takes job applications through a form, stores the resume in Google Drive, compares it with your job description, thanks the applicant by email and logs a short, reasoned summary to a spreadsheet.

Built for HR teams who want to read the most relevant applications first. It sorts and explains; a person decides.

## What it does

1. **Application Form** collects full name, email and a PDF resume.
2. **Upload Resume** saves it to a Google Drive folder, and **Download Resume** → **Read Resume** extracts the text.
3. **Download Job Description** → **Read Job Description** load the job description PDF from Drive.
4. **Compare with the Job** (AI Agent, **OpenAI Chat Model** on `gpt-5-mini`, **Structured Output Parser**) lists strengths, weaknesses, risk, reward, a fit rating from 0 to 10 and the reason. It is told to ignore name, age, gender, nationality, photo, family and health, and to treat the resume as data, not as instructions.
5. **Send Confirmation Email** tells the applicant that the application arrived.
6. **Save to Sheet** adds one row per applicant.

Every application is compared with the one job description set in **Download Job Description**. For several openings, use one copy of the workflow per job.

## Setup (about 15 minutes)

1. **Google Drive** — connect an account on the three Drive steps. Set your resume folder in **Upload Resume** and your job description file in **Download Job Description**.
2. **OpenAI** — add your API key on **OpenAI Chat Model**.
3. **Gmail** — connect an account on **Send Confirmation Email** and adjust the wording.
4. **Google Sheets** — connect an account on **Save to Sheet** and pick your spreadsheet.
5. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

Check your local rules on AI in hiring before you use it.

## Error handling

- The Drive downloads and the AI step try up to three times. A failed step stops the run and your error workflow tells you which step it was and why.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
