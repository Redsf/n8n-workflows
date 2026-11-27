# ERPNext Applicant Screener

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Every new Job Applicant in ERPNext gets their resume scored against the requirements written in the Job Opening. The score, a two-sentence summary and any missing requirements are saved back on the applicant, and strong matches are posted to the hiring channel.

Built for HR teams on ERPNext who want a consistent first pass over every resume, without letting software reject people on its own.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **New Job Applicant** (Webhook) is called by an ERPNext webhook on *Job Applicant → after insert*, with the applicant's `name`.
2. **Load Applicant** and **Load Job Opening** (ERPNext) fetch the applicant and the opening they applied for.
3. **Resume Attached?** sends applicants without a resume to **Flag Missing Resume** (Slack) instead of scoring them.
4. **Download Resume** (HTTP Request) → **Read Resume Text** (Extract from File, PDF).
5. **Score Fit for Role** (Information Extractor, **Claude (Screening)**, temperature 0) returns a 0–100 fit score, requirements met, requirements missing and a summary. It is told to ignore name, age, gender, nationality and school prestige.
6. **Apply Shortlist Rule** (Code) makes the decision in plain code: shortlist only if the score is 75+ **and** nothing required is missing. Everyone else stays open for a person to review. Nobody is rejected automatically.
7. **Save Score to ERPNext** writes `custom_ai_fit_score`, `custom_ai_summary` and `custom_ai_missing` and sets shortlisted applicants to *Hold*. **Shortlisted?** → **Tell Recruiter** (Slack).
8. **On Workflow Error** → **Describe Failure** → **Alert Ops on Slack**.

## Sample result

From a test run (sample Backend Engineer opening and resume):

```json
{ "applicantName": "Priya Raman", "score": 96, "decision": "shortlist", "missing": "none",
  "summary": "Backend developer with 5 years of Python experience who meets all four must-have requirements and both nice-to-haves (AWS and Celery). Strong evidence of hands-on REST API design, PostgreSQL tuning and Docker-based deployment." }
```

## Setup (about 20 minutes)

1. **ERPNext custom fields:** on *Job Applicant* add `custom_ai_fit_score` (Int), `custom_ai_summary` (Small Text), `custom_ai_missing` (Small Text).
2. **ERPNext webhook:** *Webhook → Job Applicant → after_insert*, POST to this workflow's production URL with JSON `{"name": "{{ doc.name }}"}`.
3. **Credentials:** an ERPNext API credential on the three ERPNext nodes; on **Download Resume**, a header credential `Authorization: token <api_key>:<api_secret>`, and replace `YOUR-ERPNEXT-SITE` in its URL.
4. **Slack:** set your channels on **Tell Recruiter**, **Flag Missing Resume** and **Alert Ops on Slack**.
5. Write clear "must have" lines in each Job Opening description: that's what the score is measured against.

## Design choices

- **The AI suggests, code decides.** The shortlist rule is two lines anyone can read and change.
- **No automatic rejections.** A person looks at everyone who isn't shortlisted.
- **Bias guardrails in the prompt.** Only job-relevant evidence counts; a missing mention counts as missing, not assumed.
- **Errors in the same workflow.**

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart LR
    subgraph G0 ["New Job Applicant"]
        N0(["New Job Applicant<br/><small>webhook</small>"])
        N1["Load Applicant<br/><small>erpNext</small>"]
        N2["Load Job Opening<br/><small>erpNext</small>"]
        N3{{"Resume Attached?<br/><small>if</small>"}}
        N4["Download Resume<br/><small>httpRequest</small>"]
        N5["Read Resume Text<br/><small>extractFromFile</small>"]
        N6["Score Fit for Role<br/><small>informationExtractor</small>"]
        N7["Claude (Screening)<br/><small>lmChatAnthropic</small>"]
        N8["Apply Shortlist Rule<br/><small>code</small>"]
        N9["Save Score to ERPNext<br/><small>erpNext</small>"]
        N10{{"Shortlisted?<br/><small>if</small>"}}
        N11["Tell Recruiter<br/><small>slack</small>"]
        N12["Flag Missing Resume<br/><small>slack</small>"]
    end
    subgraph G1 ["Error handling"]
        N13(["On Workflow Error<br/><small>errorTrigger</small>"])
        N14["Describe Failure<br/><small>code</small>"]
        N15["Alert Ops on Slack<br/><small>slack</small>"]
    end
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 -->|true| N4
    N3 -->|false| N12
    N4 --> N5
    N5 --> N6
    N6 --> N8
    N8 --> N9
    N9 --> N10
    N10 --> N11
    N13 --> N14
    N14 --> N15
    N7 -.languageModel.-> N6

    class N0 trigger
    class N13 errorPath
    class N7 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
