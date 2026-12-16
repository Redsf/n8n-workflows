# HN Who's Hiring Matcher

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Once a month, this finds the new Hacker News "Who is hiring?" thread, scores every job post against your profile with Claude, saves strong matches to Google Sheets and emails you a digest.

Built for job seekers who want the monthly HN thread filtered down to the handful of roles that actually fit.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Monthly on the 2nd** (Schedule, 9am) → **Job Search Settings** (Set) holds your profile, minimum score, how many posts to score, the sheet ID and your email.
2. **Find Who's Hiring Threads** (HTTP Request to the HN Algolia API, newest posts by `whoishiring`) → **Pick Latest Thread** (Code) picks the newest thread titled "Ask HN: Who is hiring? (Month Year)".
3. **Load Thread Comments** (HTTP Request) → **One Item per Job Post** (Code) keeps top-level posts only, with the HTML cleaned.
4. **Score Fit with AI** (Basic LLM Chain with **Claude Model** and **Fit Schema**) returns company, role, location, a 1-10 score and a one-line reason.
5. **Strong Matches Only** (Filter, score ≥ minimum) → **Build Match Row** (Set) → **Save Matches** (Google Sheets).
6. **Collect Matches** (Aggregate) → **Email Match Digest** (Gmail).

## Sample result

Live run on 27 Nov 2026: the workflow found **"Ask HN: Who is hiring? (November 2026)"**. Two sample job posts were then scored against the default profile:

```json
{ "company": "Acme Robotics", "role": "Automation Engineer", "location": "Remote (EU timezones)", "score": 9 }
{ "company": "Big Bank", "role": "Senior Java Engineer", "location": "New York, ONSITE", "score": 1 }
```

Only the first passed the minimum score of 7.

## Setup (about 10 minutes)

1. **Job Search Settings** — describe yourself in `profile` (stack, years, location, company-size preferences), then set `minScore`, `maxPostsToScore`, the Google Sheet ID and your email.
2. **Google Sheets** — connect an account on **Save Matches** (columns: Month, Score, Company, Role, Location, Why, Link).
3. **Anthropic** — connect an account on **Claude Model**.
4. **Gmail** — connect an account on **Email Match Digest**.
5. No API key is needed for Hacker News.
6. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Finds the right thread.** It searches by date and checks the title, so an older thread with more votes can't win.
- **Structured scores.** The schema makes every post comparable and easy to sort in the sheet.
- **Capped cost.** `maxPostsToScore` limits how many posts go to Claude each month.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
