# ERPNext Applicant Screener

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Every new Job Applicant in ERPNext gets their resume scored against the requirements written in the Job Opening. The score, a short summary and any missing requirements are saved back on the applicant, and strong matches are posted to the hiring channel.

Built for HR teams on ERPNext who want a consistent first pass over every resume, without letting software reject people on its own.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **New Job Applicant** (Webhook) is called by an ERPNext webhook on *Job Applicant → after insert*, and **Screening Settings** (Set) holds your ERPNext address, shortlist score and hiring channel. **Has Applicant ID?** (If) stops a call without an applicant ID and tells you through your error workflow.
2. **Load Applicant** and **Load Job Opening** (ERPNext) fetch the applicant and the opening. **Resume Attached?** (If) sends applicants without one to **Flag Missing Resume** (Slack). **Skip Repeat Applicant** (Remove Duplicates) makes sure the same resume is scored once, even if ERPNext calls twice.
3. **Download Resume** (HTTP Request with the ERPNext credential) → **Read Resume Text** (Extract from File).
4. **Score Fit with AI** (Basic LLM Chain with **Claude Model** and **Fit Schema**) returns a 0–100 fit score, requirements met and missing, and a summary. It ignores name, age, gender, nationality and school prestige.
5. **Apply Shortlist Rule** (Code) decides in plain code: shortlist only with a score at or above the setting **and** nothing required missing. Nobody is rejected automatically.
6. **Save Score to ERPNext** writes the score, summary and missing items, and **Shortlisted?** (If) sends strong matches to **Tell Recruiter** (Slack).

## Sample result

From a test run (sample Backend Engineer opening and resume):

```json
{ "applicantName": "Priya Raman", "score": 97, "shortlisted": true, "status": "Hold", "missing": "none" }
```

## Setup (about 20 minutes)

1. **Screening Settings** — set your ERPNext site address, the shortlist score (default 75), the status for shortlisted applicants and the Slack channel.
2. **ERPNext custom fields** — on *Job Applicant* add `custom_ai_fit_score` (Int), `custom_ai_summary` (Small Text) and `custom_ai_missing` (Small Text).
3. **ERPNext webhook** — *Job Applicant → after_insert*, POST to this workflow's production URL with `{"name": "{{ doc.name }}"}`.
4. **ERPNext** — connect an API credential on **Load Applicant**, **Load Job Opening**, **Download Resume** and **Save Score to ERPNext**.
5. **Anthropic** — connect an account on **Claude Model**.
6. **Slack** — connect an account on **Tell Recruiter** and **Flag Missing Resume**.
7. Write clear "must have" lines in each Job Opening: that's what the score is measured against.
8. **Webhook key** — on **New Job Applicant**, create a *Header Auth* credential: name `X-Webhook-Key`, value a long random text. In ERPNext, add it under *Webhook Headers*. Calls without the key are refused.
9. **Error handling:** import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **The AI suggests, code decides.** The shortlist rule is a few lines anyone can read and change.
- **No automatic rejections.** A person looks at everyone who isn't shortlisted.
- **Bias guardrails in the prompt.** Only job-relevant evidence counts; a missing mention counts as missing, not assumed.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
