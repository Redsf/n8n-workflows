# AI Screening Interview (Chat)

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

A first-round screening interview candidates can take by chat at any time. The questions for each role come from a Google Sheet, Claude asks them one at a time, and the finished interview lands in a results sheet with a neutral score and summary.

Built for teams hiring for several roles at once who want every candidate asked the same questions in the same way.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Candidate Chat** (Chat Trigger, hosted) is the link you send to candidates, and **Interview Settings** (Set) holds your company name, interview sheet and hiring channel.
2. **Interviewer** (AI Agent with **Claude Model** and **Chat Memory**) asks for the role and name, then calls **Get Interview Questions** (Google Sheets) and uses only that role's questions, in order.
3. It asks one question at a time, allows one short follow-up if an answer is vague, gives no hints, and won't discuss salary, visa status, age, family, health or religion.
4. After the last answer it calls **Save Interview Result** (Google Sheets) once, with a 1–5 score per question and a 3-sentence summary, then **Notify Hiring Team** (Slack).

## Sample conversation

From a test run with a sample question bank:

> **Candidate:** Hi, I applied for Customer Success Manager. My name is Daniel Okafor.
>
> **Interviewer:** Hi Daniel, welcome. I'll ask two questions, one at a time. Question 1: Tell me about a customer who was close to leaving and what you did.

## Setup (about 15 minutes)

1. **Interview Settings** — set your company name, the interview sheet ID, the Slack channel and how soon you reply.
2. **Google Sheets** — give the sheet two tabs: `Question Bank` (`Role, Order, Question, What a good answer covers`) and `Interview Results` (`Candidate, Role, Scores, Average Score, Summary, Chat ID, Completed At`).
3. **Anthropic** — connect an account on **Claude Model**.
4. **Google Sheets** and **Slack** — connect accounts on the three tools.
5. Activate and send candidates the chat URL from **Candidate Chat**.
6. **Error handling:** import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Questions live in a sheet, not the prompt.** Recruiters add or change roles without touching the workflow.
- **Same interview for everyone.** Fixed order, one follow-up at most, no hints.
- **A screen, not a decision.** Scores and summaries help a person decide who to call.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["Candidate Chat<br/><small>chatTrigger</small>"])
    N1["Interview Settings<br/><small>set</small>"]
    N2["Interviewer<br/><small>agent</small>"]
    N3["Claude Model<br/><small>lmChatAnthropic</small>"]
    N4["Chat Memory<br/><small>memoryBufferWindow</small>"]
    N5["Get Interview Questions<br/><small>googleSheetsTool</small>"]
    N6["Save Interview Result<br/><small>googleSheetsTool</small>"]
    N7["Notify Hiring Team<br/><small>slackTool</small>"]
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
