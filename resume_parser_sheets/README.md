# Resume Parser to Google Sheets

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Candidates upload a PDF resume on a hosted form. Claude turns it into a clean row (contact details, current role, total years of experience, skills, education and links) in a Google Sheet, updates the row if the same person applies again, and tells the recruiter on Slack.

Built for small recruiting teams who want every applicant in one searchable sheet without retyping CVs.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Resume Upload Form** (n8n Form: PDF upload + role) → **Parser Settings** (Set) holds the candidates sheet and Slack channel.
2. **Read Resume Text** (Extract from File, PDF) → **Readable Text?** (If) sends scans with no text to **Flag Unreadable Resume** (Slack) instead of guessing.
3. **Parse Resume with AI** (Basic LLM Chain with **Claude Model** and **Resume Schema**) copies facts exactly, calculates total years from the listed dates (today's date is passed in for "present"), and leaves out age, photo, marital status and nationality.
4. **Build Candidate Row** (Set) → **Save Candidate** (Google Sheets, update by email) → **Notify Recruiter** (Slack).

## Sample output

From a test run with a sample two-role resume (Mar 2023–present and Sep 2021–Feb 2023):

```json
{ "Name": "AMARA OKOYE", "Applied For": "Data Analyst", "Current Role": "Data Analyst at Northwind Retail",
  "Years Experience": 5.2, "Skills": "SQL, Python (pandas), Power BI, Excel, A/B testing, dbt",
  "Education": "BSc Mathematics, University of Leeds, 2021" }
```

## Setup (about 10 minutes)

1. **Parser Settings** — set the candidates sheet ID and Slack channel.
2. **Google Sheets** — give the sheet a `Candidates` tab with `Email, Name, Applied For, Phone, Location, Current Role, Years Experience, Skills, Education, Links, Received At`.
3. **Anthropic** — connect an account on **Claude Model**.
4. **Google Sheets** and **Slack** — connect accounts on **Save Candidate**, **Notify Recruiter** and **Flag Unreadable Resume**.
5. Activate and share the form URL from **Resume Upload Form**.
6. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Facts only.** Missing details stay empty instead of being guessed.
- **No sensitive extras.** Age, photo, marital status and nationality are never stored.
- **One row per person.** Re-applications update the existing row by email.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["Resume Upload Form<br/><small>formTrigger</small>"])
    N1["Parser Settings<br/><small>set</small>"]
    N2["Read Resume Text<br/><small>extractFromFile</small>"]
    N3{{"Readable Text?<br/><small>if</small>"}}
    N4["Parse Resume with AI<br/><small>chainLlm</small>"]
    N5["Claude Model<br/><small>lmChatAnthropic</small>"]
    N6["Resume Schema<br/><small>outputParserStructured</small>"]
    N7["Build Candidate Row<br/><small>set</small>"]
    N8["Save Candidate<br/><small>googleSheets</small>"]
    N9["Notify Recruiter<br/><small>slack</small>"]
    N10["Flag Unreadable Resume<br/><small>slack</small>"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 -->|true| N4
    N3 -->|false| N10
    N4 --> N7
    N7 --> N8
    N8 --> N9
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
