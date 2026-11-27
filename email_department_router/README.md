# Email Department Router

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Claude reads each new email in a shared inbox and forwards it to the right team (sales, support, billing or partnerships) with a one-line summary, archives spam, and flags urgent ones on Slack.

Built for small companies with one public inbox where messages wait until someone has time to sort them.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **New Shared Inbox Email** (Gmail Trigger, every 2 minutes) → **Routing Settings** (Set) holds each team's inbox and the urgent channel.
2. **Skip Automated Mail** (Code) drops newsletters, receipts and bounces.
3. **Classify Email with AI** (Basic LLM Chain with **Claude Model** and **Routing Schema**) returns the department, whether it's urgent (outages, security, legal threats, a customer about to leave) and a summary.
4. **Pick Team Inbox** (Set) looks up the team address. **Is it Spam?** (If):
   - Yes: **Archive Spam** (Gmail, removes it from the inbox).
   - No: **Forward to Team** (Gmail, with the summary on top and reply-to set to the sender) → **Urgent?** (If) → **Alert Team on Slack**.

## Sample result

From a test run with three emails:

| Email | Routed to | Urgent |
|---|---|---|
| "Our dashboard has been down for 2 hours" | support | yes, Slack alert |
| "Quote for 40 seats" | sales | no |
| "Rank #1 on Google guaranteed!!!" | archived as spam | no |

## Setup (about 10 minutes)

1. **Routing Settings** — put each team's address in `teams` (sales, support, billing, partnerships, other) and set the Slack channel for urgent mail.
2. **Gmail** — connect the shared inbox on the trigger, **Archive Spam** and **Forward to Team**.
3. **Anthropic** — connect an account on **Claude Model**.
4. **Slack** — connect an account on **Alert Team on Slack**.
5. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Teams answer the sender directly.** Forwards carry reply-to, so nothing bounces back through the shared inbox.
- **Routing table is data.** Add or change a team by editing one Settings field.
- **Urgency is narrow on purpose.** Only real emergencies ping Slack, so alerts stay trusted.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["New Shared Inbox Email<br/><small>gmailTrigger</small>"])
    N1["Routing Settings<br/><small>set</small>"]
    N2["Skip Automated Mail<br/><small>code</small>"]
    N3["Classify Email with AI<br/><small>chainLlm</small>"]
    N4["Claude Model<br/><small>lmChatAnthropic</small>"]
    N5["Routing Schema<br/><small>outputParserStructured</small>"]
    N6["Pick Team Inbox<br/><small>set</small>"]
    N7{{"Is it Spam?<br/><small>if</small>"}}
    N8["Archive Spam<br/><small>gmail</small>"]
    N9["Forward to Team<br/><small>gmail</small>"]
    N10{{"Urgent?<br/><small>if</small>"}}
    N11["Alert Team on Slack<br/><small>slack</small>"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N6
    N6 --> N7
    N7 -->|true| N8
    N7 -->|false| N9
    N9 --> N10
    N10 --> N11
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
