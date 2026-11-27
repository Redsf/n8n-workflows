# HR Policy Assistant (BambooHR)

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

A chat assistant that answers employees' policy and benefits questions from your employee handbook, points them to the right form in BambooHR, and hands anything personal or unclear to the HR team on Slack.

Built for small HR teams who answer the same leave, sick pay and benefits questions every week.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Ask HR** (Chat Trigger) → **HR Settings** (Set) holds the company name, handbook link, HR Slack channel and HR email.
2. **HR Assistant** (AI Agent with **Claude Model** and **Chat Memory**) has three tools:
   - **Read Employee Handbook** (Google Docs): every policy answer comes from here, with the section name.
   - **List HR Documents** (BambooHR, company files): finds forms and guides by name.
   - **Ask HR Team** (Slack): used when the handbook doesn't cover it, or when the employee asks for a person.
3. The agent never discusses anyone's pay, performance or personal records.

## Sample result

From a test run with a sample handbook and sample BambooHR files. Question: "How many sick days do I get, and is there a form for claiming the cycle-to-work scheme?"

> **Sick days:** Under *Section 5 – Sickness absence*, you get up to 10 days of full company sick pay in any rolling 12 months. After that, you move to Statutory Sick Pay. Tell your manager before 10am on the first day you're off. You'll need a fit note after 7 calendar days.
>
> **Cycle to Work:** Yes, there's a form called **"Cycle to Work application form.pdf"** in the Benefits category. *Section 8 – Benefits* says the scheme covers up to £1,000 and runs through Cyclescheme.

The agent called both the handbook and the BambooHR tool in one turn.

## Setup (about 10 minutes)

1. **HR Settings** — set your company name, the handbook Google Doc URL, the HR Slack channel and the HR email.
2. **Google Docs** — connect an account on **Read Employee Handbook**.
3. **BambooHR** — connect an API key on **List HR Documents**.
4. **Anthropic** — connect an account on **Claude Model**.
5. **Slack** — connect an account on **Ask HR Team**.
6. Open the chat from **Ask HR** (or embed it) and share the link with employees.
7. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Handbook is the source.** Answers quote the section, so employees can check.
- **Private stays private.** Pay, performance and personal records always go to a person.
- **Forms by name.** The BambooHR tool lists real company files, so links are never made up.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["Ask HR<br/><small>chatTrigger</small>"])
    N1["HR Settings<br/><small>set</small>"]
    N2["HR Assistant<br/><small>agent</small>"]
    N3["Claude Model<br/><small>lmChatAnthropic</small>"]
    N4["Chat Memory<br/><small>memoryBufferWindow</small>"]
    N5["Read Employee Handbook<br/><small>googleDocsTool</small>"]
    N6["List HR Documents<br/><small>bambooHrTool</small>"]
    N7["Ask HR Team<br/><small>slackTool</small>"]
    N0 --> N1
    N1 --> N2
    N3 -.languageModel.-> N2
    N4 -.memory.-> N2
    N5 -.tool.-> N2
    N6 -.tool.-> N2
    N7 -.tool.-> N2

    class N0 trigger
    class N3,N4,N5,N6,N7 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
