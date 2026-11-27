# Inbox Triage with Slack Approval

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Claude reads each real email in your inbox, writes a one-line summary and a draft reply, and asks you in Slack before anything is sent. You approve with one tap, or say you'll handle it yourself.

Built for owners and managers who live in Slack and want email handled without giving an AI permission to send on its own.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **New Inbox Email** (Gmail Trigger, every 5 minutes) fetches unread inbox mail, excluding promotions, social and updates.
2. **Skip Automated Mail** (Code) drops newsletters, receipts and no-reply senders using the sender and mail headers.
3. **Summarise and Draft** (Information Extractor, **Claude (Triage)**) returns a summary, whether a reply is needed, urgency and a draft. Drafts never agree to prices, dates, refunds or contracts; they say you'll confirm.
4. **Needs a Reply?**
   - yes → **Ask Me to Approve Reply** (Slack, send and wait, 24h limit) → **Approved?** → **Send Approved Reply** (Gmail, reply in thread)
   - no → **Post FYI Summary** (Slack)
5. **On Workflow Error** → **Describe Failure** → **Alert Ops on Slack**.

## Sample result

From a test run with one customer email and one newsletter (the newsletter was skipped):

```json
{ "summary": "Maria Lopez asks whether you can cater an office lunch for about 40 people on 12 December, with vegetarian options, and wants a rough idea of the cost.",
  "needs_reply": true, "urgency": "this_week",
  "draft_reply": "Hi Maria,\n\nThank you for getting in touch about catering an office lunch for about 40 people on 12 December with vegetarian options. I will confirm our availability for that date and the pricing and get back to you shortly.\n\nBest regards" }
```

## Setup (about 10 minutes)

1. **Gmail:** connect an account on the trigger and **Send Approved Reply**. Adjust the search query if you want only certain labels.
2. **Slack:** connect an account on the three Slack nodes; set the channel (currently `inbox-review`, use a private one).
3. **Claude:** connect an Anthropic account on **Claude (Triage)**.

## Design choices

- **Nothing sends without a tap.** The AI drafts; you decide.
- **No AI on newsletters.** Automated mail is filtered in code first.
- **No promises in drafts.** Money, dates and commitments are always left for you.
- **Errors in the same workflow.**

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart LR
    subgraph G0 ["New Inbox Email"]
        N0(["New Inbox Email<br/><small>gmailTrigger</small>"])
        N1["Skip Automated Mail<br/><small>code</small>"]
        N2["Summarise and Draft<br/><small>informationExtractor</small>"]
        N3["Claude (Triage)<br/><small>lmChatAnthropic</small>"]
        N4{{"Needs a Reply?<br/><small>if</small>"}}
        N5["Ask Me to Approve Reply<br/><small>slack</small>"]
        N6{{"Approved?<br/><small>if</small>"}}
        N7["Send Approved Reply<br/><small>gmail</small>"]
        N8["Post FYI Summary<br/><small>slack</small>"]
    end
    subgraph G1 ["Error handling"]
        N9(["On Workflow Error<br/><small>errorTrigger</small>"])
        N10["Describe Failure<br/><small>code</small>"]
        N11["Alert Ops on Slack<br/><small>slack</small>"]
    end
    N0 --> N1
    N1 --> N2
    N2 --> N4
    N4 -->|true| N5
    N4 -->|false| N8
    N5 --> N6
    N6 --> N7
    N9 --> N10
    N10 --> N11
    N3 -.languageModel.-> N2

    class N0 trigger
    class N9 errorPath
    class N3 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
