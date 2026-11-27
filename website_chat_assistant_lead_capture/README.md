# Website Chat Assistant with Lead Capture

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

A chat widget for your website that answers visitors in your brand voice using only what your company guide says, and turns anyone who wants a quote, booking or call back into a lead in Google Sheets plus a Slack ping for sales.

Built for small service businesses that get the same questions about prices and hours, and lose leads when nobody replies after hours.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Website Chat** (Chat Trigger, hosted) opens a public chat page you can link or embed, and **Chat Settings** (Set) holds your business name, guide link, leads sheet and sales channel.
2. **Brand Assistant** (AI Agent with **Claude Model** and **Visitor Memory**) answers each message. Before any factual answer it calls **Read Company Guide** (Google Docs) and uses only what the guide says; if the guide doesn't cover it, it says so and offers a follow-up.
3. When a visitor wants a quote, booking or call back, the agent collects name, email and need, then calls **Save Lead** (Google Sheets) and **Notify Sales Team** (Slack).

## Sample conversation

From a test run with a sample cleaning-company guide:

> **Visitor:** How much is a deep clean for a 2-bedroom flat, and are you open Saturdays?
>
> **Assistant:** A deep clean for a 2-bed flat is £160. We're open Saturdays from 9am to 2pm. Want me to help you book one?

## Setup (about 10 minutes)

1. **Chat Settings** — set your business name, the Google Doc URL of your company guide (services, prices, hours, policies, brand voice), the leads sheet ID and the Slack channel.
2. **Google Sheets** — give the leads sheet a `Website Leads` tab with `Name, Email, Need, Chat ID, Received At`.
3. **Anthropic** — connect an account on **Claude Model**.
4. **Google Docs**, **Google Sheets** and **Slack** — connect accounts on **Read Company Guide**, **Save Lead** and **Notify Sales Team**.
5. Activate, open the chat URL from **Website Chat**, and embed it on your site.
6. **Error handling:** import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **One source of truth.** Facts come from one Google Doc you can edit any time, never from the model's memory.
- **No made-up prices or promises.** If the guide doesn't say it, the assistant won't either.
- **Asks only what it needs.** Name, email and need: no phone, payment details or passwords.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["Website Chat<br/><small>chatTrigger</small>"])
    N1["Chat Settings<br/><small>set</small>"]
    N2["Brand Assistant<br/><small>agent</small>"]
    N3["Claude Model<br/><small>lmChatAnthropic</small>"]
    N4["Visitor Memory<br/><small>memoryBufferWindow</small>"]
    N5["Read Company Guide<br/><small>googleDocsTool</small>"]
    N6["Save Lead<br/><small>googleSheetsTool</small>"]
    N7["Notify Sales Team<br/><small>slackTool</small>"]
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
