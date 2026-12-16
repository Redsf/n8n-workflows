# Zoom Meeting Follow-up to ClickUp

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

When Zoom finishes a meeting's transcript, Claude writes short minutes, lists the decisions, and turns every action item someone took on into a ClickUp task. A recap with links to the new tasks goes to Slack.

Built for agencies and client teams who run several calls a day and lose follow-ups between meetings.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Zoom Event** (Webhook) receives Zoom events, and **Meeting Settings** (Set) holds the ClickUp team, space, list and Slack channel.
2. **Route Zoom Event** (Switch):
   - *Zoom check:* **Sign Zoom Challenge** (Crypto, HMAC-SHA256 with your Zoom secret token stored as a credential) → **Answer Zoom Check**, so Zoom can verify the endpoint.
   - *Transcript ready:* **Acknowledge Zoom** replies at once, then **Download Transcript** (HTTP Request) → **Clean Transcript** (Code turns WebVTT into `Speaker: text` lines).
   - *Other event:* **Ignore Other Events**.
3. **Write Minutes with AI** (Basic LLM Chain with **Claude Model** and **Minutes Schema**) returns a summary, decisions and action items with owner, due date (only if one was said) and priority.
4. **One Item per Action** (Split Out) → **Create ClickUp Task** → **Collect Created Tasks** (Aggregate) → **Post Recap to Slack**.

## Sample output

From a test run with a short sample transcript (meeting on 26 Nov):

```json
{ "decisions": ["Go-live moves to 15 December."],
  "actionItems": [
    { "task": "Send the data export to the team", "owner": "Dana Cole", "dueDate": "2026-12-04", "priority": 2 },
    { "task": "Set up the staging workspace", "owner": "Tom Reyes", "dueDate": "", "priority": 3 },
    { "task": "Send everyone the revised timeline", "owner": "Priya Shah", "dueDate": "2026-11-27", "priority": 3 } ] }
```

## Setup (about 20 minutes)

1. **Zoom app** — in the Zoom App Marketplace create a webhook-only app, subscribe to *Recording → Transcript files have completed*, and set the endpoint to this workflow's production URL. Turn on cloud recording with audio transcripts.
2. **Zoom secret token** — create a *Crypto* credential holding the app's secret token and connect it on **Sign Zoom Challenge**.
3. **Meeting Settings** — set your ClickUp team, space and list IDs and the Slack channel.
4. **ClickUp** — connect an API token on **Create ClickUp Task**.
5. **Anthropic** — connect an account on **Claude Model**.
6. **Slack** — connect an account on **Post Recap to Slack**.
7. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Only real commitments become tasks.** Owners and dates are taken from what was said, never invented.
- **Zoom's handshake handled properly.** The webhook check is signed with the official Crypto node, with the secret kept in a credential.
- **Reply first, work after.** Zoom gets its response immediately; the AI work happens afterwards.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["Zoom Event<br/><small>webhook</small>"])
    N1["Meeting Settings<br/><small>set</small>"]
    N2{{"Route Zoom Event<br/><small>switch</small>"}}
    N3["Sign Zoom Challenge<br/><small>crypto</small>"]
    N4(["Answer Zoom Check<br/><small>respondToWebhook</small>"])
    N5(["Acknowledge Zoom<br/><small>respondToWebhook</small>"])
    N6["Download Transcript<br/><small>httpRequest</small>"]
    N7["Clean Transcript<br/><small>code</small>"]
    N8["Write Minutes with AI<br/><small>chainLlm</small>"]
    N9["Claude Model<br/><small>lmChatAnthropic</small>"]
    N10["Minutes Schema<br/><small>outputParserStructured</small>"]
    N11["One Item per Action<br/><small>splitOut</small>"]
    N12["Create ClickUp Task<br/><small>clickUp</small>"]
    N13["Collect Created Tasks<br/><small>aggregate</small>"]
    N14["Post Recap to Slack<br/><small>slack</small>"]
    N15(["Ignore Other Events<br/><small>respondToWebhook</small>"])
    N16{{"Any Tasks?<br/><small>if</small>"}}
    N0 --> N1
    N1 --> N2
    N2 -->|Zoom check| N3
    N2 -->|Transcript ready| N5
    N2 -->|fallback| N15
    N3 --> N4
    N5 --> N6
    N6 --> N7
    N7 --> N8
    N8 --> N16
    N11 --> N12
    N12 --> N13
    N13 --> N14
    N16 -->|true| N11
    N16 -->|false| N14
    N9 -.languageModel.-> N8
    N10 -.outputParser.-> N8

    class N0,N4,N5,N15 trigger
    class N9,N10 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
