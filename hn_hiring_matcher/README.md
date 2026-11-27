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

```mermaid
flowchart TD
    N0(["Monthly on the 2nd<br/><small>scheduleTrigger</small>"])
    N1["Job Search Settings<br/><small>set</small>"]
    N2["Pick Latest Thread<br/><small>code</small>"]
    N3["Load Thread Comments<br/><small>httpRequest</small>"]
    N4["One Item per Job Post<br/><small>code</small>"]
    N5["Score Fit with AI<br/><small>chainLlm</small>"]
    N6["Claude Model<br/><small>lmChatAnthropic</small>"]
    N7["Fit Schema<br/><small>outputParserStructured</small>"]
    N8{{"Strong Matches Only<br/><small>filter</small>"}}
    N9["Build Match Row<br/><small>set</small>"]
    N10["Save Matches<br/><small>googleSheets</small>"]
    N11["Collect Matches<br/><small>aggregate</small>"]
    N12["Email Match Digest<br/><small>gmail</small>"]
    N13["Find Who's Hiring Threads<br/><small>httpRequest</small>"]
    N0 --> N1
    N2 --> N3
    N3 --> N4
    N4 --> N5
    N5 --> N8
    N8 --> N9
    N9 --> N10
    N10 --> N11
    N11 --> N12
    N1 --> N13
    N13 --> N2
    N6 -.languageModel.-> N5
    N7 -.outputParser.-> N5

    class N0 trigger
    class N6,N7 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
