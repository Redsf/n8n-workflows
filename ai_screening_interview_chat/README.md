# AI Screening Interview (Chat)

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

A first-round screening interview candidates can take by chat at any time. The questions for each role come from a Google Sheet, Claude asks them one at a time, and the finished interview lands in a results sheet with a neutral score and summary.

Built for teams hiring for several roles at once who want every candidate asked the same questions in the same way.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Candidate Chat** (Chat Trigger, hosted) is the link you send to candidates.
2. **Interviewer** (AI Agent, **Claude Model**, **Chat Memory** keeps 30 turns) asks for the role and name, then calls **Get Interview Questions** (Google Sheets tool) and uses only that role's questions, in order.
3. It asks one question at a time, allows one short follow-up if an answer is vague, gives no hints, and refuses to discuss salary, visa status, age, family, health or religion.
4. After the last answer it calls **Save Interview Result** (Google Sheets tool) once, with a 1–5 score per question and a 3-sentence summary, then **Notify Hiring Team** (Slack tool).
5. **On Workflow Error** → **Describe Failure** → **Alert Ops on Slack**.

## Sample conversation

From a test run with a sample question bank:

> **Candidate:** Hi, I applied for Customer Success Manager. My name is Daniel Okafor.
>
> **Interviewer:** Hi Daniel, welcome. I'll ask two questions, one at a time.
> Question 1: Tell me about a customer who was close to leaving and what you did.

## Setup (about 15 minutes)

1. **Google Sheets:** one spreadsheet with two tabs:
   - `Question Bank`: `Role, Order, Question, What a good answer covers`
   - `Interview Results`: `Candidate, Role, Scores, Average Score, Summary, Chat ID, Completed At`
   Put its ID in both Sheets tools.
2. **Claude:** connect an Anthropic account on **Claude Model**.
3. **Slack:** set the channel on **Notify Hiring Team** (currently `hiring`) and **Alert Ops on Slack**.
4. Activate and send candidates the chat URL from **Candidate Chat**.

## Design choices

- **Questions live in a sheet, not the prompt.** Recruiters add or change roles without touching the workflow.
- **Same interview for everyone.** Fixed order, one follow-up at most, no hints.
- **A screen, not a decision.** Scores and summaries help a person decide who to call.
- **Errors in the same workflow.**

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart LR
    subgraph G0 ["Candidate Chat"]
        N0(["Candidate Chat<br/><small>chatTrigger</small>"])
        N1["Interviewer<br/><small>agent</small>"]
        N2["Claude Model<br/><small>lmChatAnthropic</small>"]
        N3["Chat Memory<br/><small>memoryBufferWindow</small>"]
        N4["Get Interview Questions<br/><small>googleSheetsTool</small>"]
        N5["Save Interview Result<br/><small>googleSheetsTool</small>"]
        N6["Notify Hiring Team<br/><small>slackTool</small>"]
    end
    subgraph G1 ["Error handling"]
        N7(["On Workflow Error<br/><small>errorTrigger</small>"])
        N8["Describe Failure<br/><small>code</small>"]
        N9["Alert Ops on Slack<br/><small>slack</small>"]
    end
    N7 --> N8
    N8 --> N9
    N0 --> N1
    N4 -.tool.-> N1
    N5 -.tool.-> N1
    N6 -.tool.-> N1
    N2 -.languageModel.-> N1
    N3 -.memory.-> N1

    class N0 trigger
    class N7 errorPath
    class N2,N3,N4,N5,N6 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
