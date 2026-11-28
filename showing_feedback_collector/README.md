# Showing Feedback Collector

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

An hour after each showing it emails the buyer's agent a two-minute feedback form, pre-filled with the address. When feedback comes back, Claude summarises it, it's logged per listing, the seller gets a short update, and a very interested buyer pings the listing agent in Slack.

Built for listing agents who promise sellers feedback after every showing and spend evenings chasing other agents for it.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. Two triggers share one flow: **Hourly 9-8** (Schedule) and **Showing Feedback Form** (Form). Both go to **Feedback Settings** (Set), and **Which Trigger?** (Switch) routes them.
2. Asking: **Get Recent Showings** (Google Calendar, showings that ended 1-2 hours ago) → **Pick Buyer Agents** (Code: guest email and address) → **Ask Agent for Feedback** (Gmail with a pre-filled form link).
3. Answers: **Summarise Feedback** (Basic LLM Chain with **Claude Model** and **Feedback Schema**) → **Find Listing** (Google Sheets) → **Log Feedback** (Google Sheets).
4. **Seller on File?** (If) → **Update Seller** (Gmail). **Hot Buyer?** (If) → **Alert Listing Agent** (Slack).

**Listings tab columns:** `address`, `sellerName`, `sellerEmail`, `listingAgent`. Showing events need the address as the event location and the buyer agent as a guest.

## Setup (about 15 minutes)

1. **Feedback Settings** — set the showings calendar ID, sheet ID, Slack channel and the form's production URL as the feedback link.
2. **Google Calendar** — connect an account on **Get Recent Showings**.
3. **Gmail** — connect an account on **Ask Agent for Feedback** and **Update Seller**.
4. **Anthropic** — connect an account on **Claude Model**.
5. **Google Sheets** and **Slack** — connect accounts on **Find Listing**, **Log Feedback** and **Alert Listing Agent**.
6. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Pre-filled link.** The buyer agent doesn't retype the address or their email, which is why they actually answer.
- **Neutral words for sellers.** Claude rewrites blunt comments into something a seller can read, without changing what was said.
- **A feedback log per listing** gives you the pattern for the price-reduction conversation.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["Hourly 9-8<br/><small>scheduleTrigger</small>"])
    N1(["Showing Feedback Form<br/><small>formTrigger</small>"])
    N2["Feedback Settings<br/><small>set</small>"]
    N3{{"Which Trigger?<br/><small>switch</small>"}}
    N4["Get Recent Showings<br/><small>googleCalendar</small>"]
    N5["Pick Buyer Agents<br/><small>code</small>"]
    N6["Ask Agent for Feedback<br/><small>gmail</small>"]
    N7["Summarise Feedback<br/><small>chainLlm</small>"]
    N8["Claude Model<br/><small>lmChatAnthropic</small>"]
    N9["Feedback Schema<br/><small>outputParserStructured</small>"]
    N10["Find Listing<br/><small>googleSheets</small>"]
    N11["Log Feedback<br/><small>googleSheets</small>"]
    N12{{"Seller on File?<br/><small>if</small>"}}
    N13["Update Seller<br/><small>gmail</small>"]
    N14{{"Hot Buyer?<br/><small>if</small>"}}
    N15["Alert Listing Agent<br/><small>slack</small>"]
    N0 --> N2
    N1 --> N2
    N2 --> N3
    N3 -->|ask for feedback| N4
    N3 -->|feedback received| N7
    N4 --> N5
    N5 --> N6
    N7 --> N10
    N10 --> N11
    N11 --> N12
    N12 -->|true| N13
    N12 -->|false| N14
    N13 --> N14
    N14 --> N15
    N8 -.languageModel.-> N7
    N9 -.outputParser.-> N7

    class N0,N1 trigger
    class N8,N9 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
