# Inbox Triage with Slack Approval

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Claude reads each real email in your inbox, writes a short summary and a draft reply, and asks you in Slack before anything is sent. You approve with one tap, or say you'll handle it yourself.

Built for owners and managers who live in Slack and want email handled without giving an AI permission to send on its own.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **New Inbox Email** (Gmail Trigger, every 5 minutes) fetches unread inbox mail, excluding promotions, social and updates, and **Inbox Settings** (Set) holds your review channel and sign-off.
2. **Skip Automated Mail** (Code) drops newsletters, receipts and no-reply senders using the sender and mail headers.
3. **Summarise and Draft with AI** (Basic LLM Chain with **Claude Model** and **Triage Schema**) returns a summary, whether a reply is needed, urgency and a draft. Drafts never agree to prices, dates, refunds or contracts.
4. **Needs a Reply?** (If)
   - Yes: **Approve Reply** (Slack, waits up to 24 hours) → **Approved?** (If) → **Send Reply** (Gmail, in thread), or **Note Reply on Hold** (Slack) if you'll answer yourself.
   - No: **Post FYI Summary** (Slack).

## Sample result

From a test run with one customer email and one newsletter (the newsletter was skipped):

```json
{ "summary": "Maria Lopez asks whether you can cater an office lunch for about 40 people on 12 December, with vegetarian options, and wants a rough idea of the cost.",
  "needsReply": true, "urgency": "this_week" }
```

## Setup (about 10 minutes)

1. **Inbox Settings** — set the review channel (use a private one) and your sign-off.
2. **Gmail** — connect an account on the trigger and **Send Reply**. Adjust the search query if you only want certain labels.
3. **Slack** — connect an account on **Approve Reply**, **Note Reply on Hold** and **Post FYI Summary**.
4. **Anthropic** — connect an account on **Claude Model**.
5. **Error handling:** import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Nothing sends without a tap.** The AI drafts; you decide.
- **No AI on newsletters.** Automated mail is filtered in code first.
- **No promises in drafts.** Money, dates and commitments are always left for you.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["New Inbox Email<br/><small>gmailTrigger</small>"])
    N1["Inbox Settings<br/><small>set</small>"]
    N2["Skip Automated Mail<br/><small>code</small>"]
    N3["Summarise and Draft with AI<br/><small>chainLlm</small>"]
    N4["Claude Model<br/><small>lmChatAnthropic</small>"]
    N5["Triage Schema<br/><small>outputParserStructured</small>"]
    N6{{"Needs a Reply?<br/><small>if</small>"}}
    N7["Approve Reply<br/><small>slack</small>"]
    N8{{"Approved?<br/><small>if</small>"}}
    N9["Send Reply<br/><small>gmail</small>"]
    N10["Note Reply on Hold<br/><small>slack</small>"]
    N11["Post FYI Summary<br/><small>slack</small>"]
    N12["One Email at a Time<br/><small>splitInBatches</small>"]
    N0 --> N1
    N1 --> N2
    N2 --> N12
    N3 --> N6
    N6 -->|true| N7
    N6 -->|false| N11
    N7 --> N8
    N8 -->|true| N9
    N8 -->|false| N10
    N12 -->|loop| N3
    N9 --> N12
    N10 --> N12
    N11 --> N12
    N4 -.languageModel.-> N3
    N5 -.outputParser.-> N3

    class N0 trigger
    class N4,N5 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
