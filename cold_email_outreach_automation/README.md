# Cold Email Outreach Automation

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

A full cold-outreach sequencer that reads leads from Google Sheets, writes a personalized first-touch email with an LLM, sends it via Gmail, waits, checks the same thread for a reply, and — if there's no reply — generates and sends a follow-up email automatically. Every step updates lead status back in the source spreadsheet.

Built for a small sales or agency team running one-person cold email campaigns who want personalized, on-brand outreach without manually tracking replies in a CRM.

## What it does

1. **When clicking 'Execute workflow'** kicks off the run.
2. **Get All Leads** (Google Sheets) reads every row from the leads spreadsheet.
3. **Process One Lead at a Time** (Split In Batches) processes leads one by one.
4. **Is Status Pending?** (IF) checks whether the lead's `Status` column equals `"Pending"`; pending leads continue, anyone else is skipped and the loop moves to the next lead.
5. **Write First Email** (LangChain Agent, backed by **OpenAI Chat Model** on GPT-5-mini) writes a personalized cold email as structured JSON (subject, greeting, opening line, pain point, value proposition, CTA, fixed sign-off) based on the lead's name, company, role and industry.
6. **Build First Email** (Code) parses the agent's JSON output (with regex fallback if parsing fails) and renders both a plain-text and a styled HTML version of the email.
7. **Send Cold Email** (Gmail) sends the HTML email to the lead's address.
8. **Update Lead - Email 1 Sent** (Google Sheets) writes back the thread ID, status ("Email 1 Sent") and send date, matched on the lead's email address.
   The loop then goes back for the next lead. Once every lead has been through it, the reply check starts:
9. **Wait 3 Days** gives people time to answer.
10. **Awaiting Reply** (Filter) keeps the leads whose status is "Email 1 Sent" and that have a `Thread_ID`.
11. **Check for Reply** (Gmail) opens each lead's own email thread by its `Thread_ID`.
12. **Replied?** (IF) checks whether the lead wrote in the thread.
    - If a reply exists: **Update Lead - Replied** (Google Sheets) marks the lead `Status = "Replied"`, records the reply date and schedules a follow-up date.
    - If no reply: **Write Follow-up** (LangChain Agent, backed by **OpenAI Chat Model1**) writes a fresh-angle follow-up email (never references the first email directly) as structured JSON.
13. **Parse Follow-up Content** (Code) parses that JSON and builds the plain-text and HTML follow-up email.
14. **Send Follow-up Email** (Gmail) sends the follow-up to the lead.
15. **Update Lead - Follow-up Sent** (Google Sheets) marks the lead `Status = "Follow Up Sent"` with the send date.

An **Error Trigger** → **Slack Error Alert** pair reports failures.

## Setup (about 15 minutes)

1. **Google Sheets** — connect Google Sheets OAuth2 in **Get All Leads**, **Update Lead - Email 1 Sent**, **Update Lead - Replied** and **Update Lead - Follow-up Sent**. Replace the hardcoded spreadsheet ID (`REPLACE_WITH_SPREADSHEET_ID`) with your own leads sheet, keeping the columns: `E-mail`, `First_Name`, `Last_Name`, `Company`, `Job_Title`, `Industry`, `Status`, `Email_Sent_Date`, `Thread_ID`, `Reply_Date`, `Followup_Date`.
2. **Gmail** — connect Gmail OAuth2 in **Send Cold Email**, **Check for Reply** and **Send Follow-up Email**. Update the hardcoded `replyTo` address (`you@example.com`) in **Send Cold Email** to your real sending address.
3. **OpenAI** — add your API key in **OpenAI Chat Model** and **OpenAI Chat Model1** (both GPT-5-mini).
4. **Sender details** — the email copy is generated with a placeholder sign-off ("Your Name / Your Company / Your City") baked directly into both the AI agent prompts and the Code nodes' HTML templates (**Build First Email**, **Parse Follow-up Content**). Replace these with your own sender name, company and contact details before using this in production.
5. **Wait interval** — change the delay in **Wait 3 Days** if you want to follow up sooner or later.

## Error handling

**Error Trigger** → **Slack Error Alert** posts the failing step and message to Slack. Connect a Slack account and pick a channel before you switch the workflow on.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart LR
    subgraph G0 ["When clicking ‘Execute workflow’"]
        N0["Get All Leads<br/><small>googleSheets</small>"]
        N1["Process One Lead at a Time<br/><small>splitInBatches</small>"]
        N2{{"Is Status Pending?<br/><small>if</small>"}}
        N3["Send Cold Email<br/><small>gmail</small>"]
        N4["Update Lead - Email 1 Sent<br/><small>googleSheets</small>"]
        N5["Check for Reply<br/><small>gmail</small>"]
        N6["Update Lead - Replied<br/><small>googleSheets</small>"]
        N7["Parse Follow-up Content<br/><small>code</small>"]
        N8["Send Follow-up Email<br/><small>gmail</small>"]
        N9["Update Lead - Follow-up Sent<br/><small>googleSheets</small>"]
        N12(["When clicking ‘Execute workflow’<br/><small>manualTrigger</small>"])
        N13["OpenAI Chat Model<br/><small>lmChatOpenAi</small>"]
        N14["Write First Email<br/><small>agent</small>"]
        N15["Build First Email<br/><small>code</small>"]
        N16["Wait 3 Days<br/><small>wait</small>"]
        N17["Write Follow-up<br/><small>agent</small>"]
        N18["OpenAI Chat Model1<br/><small>lmChatOpenAi</small>"]
        N19{{"Replied?<br/><small>if</small>"}}
        N20{{"Awaiting Reply<br/><small>filter</small>"}}
    end
    subgraph G1 ["Error handling"]
        N10(["Error Trigger<br/><small>errorTrigger</small>"])
        N11["Slack Error Alert<br/><small>slack</small>"]
    end
    N0 --> N1
    N1 -->|done| N16
    N1 -->|loop| N2
    N2 -->|true| N14
    N2 -->|false| N1
    N3 --> N4
    N4 --> N1
    N5 --> N19
    N7 --> N8
    N8 --> N9
    N10 --> N11
    N12 --> N0
    N14 --> N15
    N15 --> N3
    N16 --> N20
    N17 --> N7
    N19 -->|true| N6
    N19 -->|false| N17
    N20 --> N5
    N13 -.languageModel.-> N14
    N18 -.languageModel.-> N17

    class N10 errorPath
    class N12 trigger
    class N13,N18 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
