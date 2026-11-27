# Website Chat Assistant with Lead Capture

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

A chat widget for your website that answers visitors in your brand voice using only what your company guide says, and turns anyone who wants a quote, booking or call back into a lead in Google Sheets plus a Slack ping for sales.

Built for small service businesses that get the same questions about prices and hours, and lose leads when nobody replies after hours.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Website Chat** (Chat Trigger, hosted) opens a public chat page you can link or embed.
2. **Brand Assistant** (AI Agent, **Claude (Assistant)**, **Visitor Memory**) answers each message. Before any factual answer it calls **Read Company Guide** (Google Docs tool) and only uses what the guide says. If the guide doesn't cover it, it says so and offers a follow-up.
3. When a visitor wants a quote, booking or call back, the agent collects name, email and need, then calls **Save Lead** (Google Sheets tool) and **Notify Sales Team** (Slack tool).
4. **On Workflow Error** (Error Trigger) → **Describe Failure** (Code) → **Alert Ops on Slack**.

## Sample conversation

From a test run with a sample cleaning-company guide:

> **Visitor:** How much is a deep clean for a 2-bedroom flat, and are you open Saturdays?
>
> **Assistant:** A deep clean for a 2-bed flat is £160. We're open Saturdays from 9am to 2pm. Want me to help you book one?

## Setup (about 10 minutes)

1. **Company guide:** write a Google Doc with services, prices, hours, locations, policies and a line on your brand voice. Paste its URL into **Read Company Guide**.
2. **Google Sheets:** create a sheet with a `Website Leads` tab and columns `Name, Email, Need, Chat ID, Received At`. Put its ID in **Save Lead**.
3. **Slack:** connect an account on **Notify Sales Team** and **Alert Ops on Slack**; set your channels (currently `sales-leads` and `ops-alerts`).
4. **Claude:** connect an Anthropic account on **Claude (Assistant)**.
5. Activate, open the chat URL from **Website Chat**, and embed it on your site.

## Design choices

- **One source of truth.** Facts come from one Google Doc you can edit any time, never from the model's memory.
- **No made-up prices or promises.** If the guide doesn't say it, the assistant won't either.
- **Asks only what it needs.** Name, email and need: no phone, payment details or passwords.
- **Errors in the same workflow.**

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart LR
    subgraph G0 ["Website Chat"]
        N0(["Website Chat<br/><small>chatTrigger</small>"])
        N1["Brand Assistant<br/><small>agent</small>"]
        N2["Claude (Assistant)<br/><small>lmChatAnthropic</small>"]
        N3["Visitor Memory<br/><small>memoryBufferWindow</small>"]
        N4["Read Company Guide<br/><small>googleDocsTool</small>"]
        N5["Save Lead<br/><small>googleSheetsTool</small>"]
        N6["Notify Sales Team<br/><small>slackTool</small>"]
    end
    subgraph G1 ["Error handling"]
        N7(["On Workflow Error<br/><small>errorTrigger</small>"])
        N8["Describe Failure<br/><small>code</small>"]
        N9["Alert Ops on Slack<br/><small>slack</small>"]
    end
    N0 --> N1
    N7 --> N8
    N8 --> N9
    N2 -.languageModel.-> N1
    N3 -.memory.-> N1
    N4 -.tool.-> N1
    N5 -.tool.-> N1
    N6 -.tool.-> N1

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
