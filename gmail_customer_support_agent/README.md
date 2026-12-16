# Gmail Customer Support Agent

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

An AI support agent that reads each customer email, sorts it as a delivery question, refund request or general question, and replies in the same thread under your policies.

Built for small online shops that get the same order, delivery and refund questions every day.

## What it does

1. **Gmail Trigger** checks the inbox every minute for unread mail, without promotions, social and updates.
2. **Skip Automated Mail** (Code) drops newsletters, receipts, bounces and automatic replies, so two mailboxes can never answer each other forever. It passes on the full message text.
3. **AI Agent** (**Groq Chat Model**, `openai/gpt-oss-120b`) writes the reply. Its instructions contain a sample delivery policy (Austin only, 2 to 5 business days) and refund policy (size mismatch, within 3 days), and keeps replies under 50 words.
4. **Simple Memory** is keyed on the email thread, so follow-up questions keep their context.
5. **Send Reply** answers in the same thread, to the sender only.

Replies are sent without approval. If you would rather check them first, see [Inbox Triage with Slack Approval](../inbox_triage_slack_approval).

## Setup (about 10 minutes)

1. **Gmail** — connect an account on **Gmail Trigger** and **Send Reply**. Use a support inbox, not a personal one.
2. **Groq** — add your API key on **Groq Chat Model**.
3. **Your policies** — replace the sample business details in **AI Agent** with your own before you switch it on.

## Error handling

There is no Error Trigger in this workflow. Import [Workflow Error Handler](../workflow_error_handler) and select it under *Workflow settings → Error workflow* to be told when a run fails.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["Gmail Trigger<br/><small>gmailTrigger</small>"])
    N1["Send Reply<br/><small>gmail</small>"]
    N2["Groq Chat Model<br/><small>lmChatGroq</small>"]
    N3["AI Agent<br/><small>agent</small>"]
    N4["Simple Memory<br/><small>memoryBufferWindow</small>"]
    N5["Skip Automated Mail<br/><small>code</small>"]
    N0 --> N5
    N3 --> N1
    N5 --> N3
    N2 -.languageModel.-> N3
    N4 -.memory.-> N3

    class N0 trigger
    class N2,N4 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
