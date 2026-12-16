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

Check your local rules on AI in hiring before you use it.

## Error handling

There is no Error Trigger in this workflow. Import [Workflow Error Handler](../workflow_error_handler) and select it under *Workflow settings → Error workflow* to be told when a run fails.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["Application Form<br/><small>formTrigger</small>"])
    N1["Upload Resume<br/><small>googleDrive</small>"]
    N2["Download Resume<br/><small>googleDrive</small>"]
    N3["Read Resume<br/><small>extractFromFile</small>"]
    N4["Read Job Description<br/><small>extractFromFile</small>"]
    N5["OpenAI Chat Model<br/><small>lmChatOpenAi</small>"]
    N6["Download Job Description<br/><small>googleDrive</small>"]
    N7["Structured Output Parser<br/><small>outputParserStructured</small>"]
    N8["Compare with the Job<br/><small>agent</small>"]
    N9["Send Confirmation Email<br/><small>gmail</small>"]
    N10["Save to Sheet<br/><small>googleSheets</small>"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N6
    N4 --> N8
    N6 --> N4
    N9 --> N10
    N8 --> N9
    N5 -.languageModel.-> N8
    N7 -.outputParser.-> N8

    class N0 trigger
    class N5,N7 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
