# Zendesk Ticket Triage

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Every new Zendesk ticket is categorised, prioritised and mood-tagged by Claude. The ticket gets an internal note with a one-line summary and an editable draft reply, and urgent or angry tickets are escalated to Slack.

Built for support teams who spend the first minutes of every ticket working out what it is and how bad it is.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **New Zendesk Ticket** (Zendesk Trigger, status *new*) → **Not Triaged Yet** (Filter) skips tickets that already carry the `ai_triaged` tag → **Triage Settings** (Set) holds the product name, help centre URL and escalation channel.
2. **Triage Ticket with AI** (Basic LLM Chain with **Claude Model** and **Triage Schema**) returns category, priority, sentiment, a summary and a draft reply. Drafts point how-to questions to the help centre and never promise refunds, fixes or dates.
3. **Tag and Prioritise Ticket** (Zendesk) sets priority, adds `ai_triaged`, `cat_…` and `mood_…` tags, and posts a private note with the summary and draft.
4. **Urgent or Angry?** (If) → **Escalate on Slack**.

## Sample result

From a test run with a sample ticket ("EVERYTHING IS BROKEN - can't export invoices... If this isn't fixed today we're cancelling"):

```json
{ "category": "bug", "priority": "urgent", "sentiment": "angry",
  "summary": "Grace Kim reports that her whole team gets a 500 error when exporting invoices to CSV, the third occurrence this month, with month end tomorrow and a threat to cancel if it isn't resolved today." }
```

It was escalated on Slack; the draft reply apologised and asked for details without promising a fix time.

## Setup (about 10 minutes)

1. **Zendesk** — connect an API token credential on the trigger and **Tag and Prioritise Ticket**.
2. **Triage Settings** — set your product name, help centre URL and Slack channel.
3. **Anthropic** — connect an account on **Claude Model**.
4. **Slack** — connect an account on **Escalate on Slack**.
5. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Agents stay in charge.** The draft is a private note, never sent automatically.
- **Tags make it reportable.** Category and mood tags feed straight into Zendesk views.
- **Escalation is narrow.** Only urgent or angry tickets ping Slack.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["New Zendesk Ticket<br/><small>zendeskTrigger</small>"])
    N1["Triage Settings<br/><small>set</small>"]
    N2["Triage Ticket with AI<br/><small>chainLlm</small>"]
    N3["Claude Model<br/><small>lmChatAnthropic</small>"]
    N4["Triage Schema<br/><small>outputParserStructured</small>"]
    N5["Tag and Prioritise Ticket<br/><small>zendesk</small>"]
    N6{{"Urgent or Angry?<br/><small>if</small>"}}
    N7["Escalate on Slack<br/><small>slack</small>"]
    N8{{"Not Triaged Yet<br/><small>filter</small>"}}
    N0 --> N8
    N1 --> N2
    N2 --> N5
    N5 --> N6
    N6 --> N7
    N8 --> N1
    N3 -.languageModel.-> N2
    N4 -.outputParser.-> N2

    class N0 trigger
    class N3,N4 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
