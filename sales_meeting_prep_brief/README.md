# Sales Meeting Prep Brief

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Every weekday at 7:30am, each external meeting on your calendar gets a short prep brief: who you're meeting, what their company does, what HubSpot already knows and one good opening question. Briefs arrive on WhatsApp and by email.

Built for salespeople who go from meeting to meeting and want the context on their phone before each call.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Weekdays 7:30am** (Schedule) → **Prep Settings** (Set) holds the calendar ID, your own email domain, what you sell, and your WhatsApp details.
2. **Get Today's Meetings** (Google Calendar) → **External Meetings Only** (Code) keeps meetings with at least one guest outside your domain, one item per meeting.
3. **Look Up Contact in HubSpot** (HubSpot, search by email) adds lifecycle stage, lead status and notes count.
4. **Fetch Company Website** (HTTP Request) → **Extract Website Text** (HTML) pulls the homepage text from the guest's email domain.
5. **Write Prep Brief with AI** (Basic LLM Chain with **Claude Model**) writes a 4-line brief and marks anything it doesn't know as *unknown*.
6. **Collect Briefs** (Aggregate) → **Send Brief on WhatsApp** and **Email the Same Brief**: one message for the whole day. WhatsApp only delivers it if you wrote to the number in the last 24 hours, so the email is the safe copy.

## Sample result

From a test run with one sample meeting and sample HubSpot and website data:

```
*10:00 - Brightline Logistics - Priya Nair (Head of Finance Operations)*
- *Who:* Head of Finance Operations. Background and decision authority: unknown.
- *Company:* Same-day UK freight for retailers and manufacturers. Moves 12,000 pallets a week across 9 depots. Founded 2011, 300+ retailers.
- *CRM:* Sales qualified lead, status OPEN, 2 notes logged. Deal value and next steps: unknown.
*Ask:* "How are supplier invoices approved today, and where does it slow down?"
```

## Setup (about 15 minutes)

1. **Google Calendar** — connect an account on **Get Today's Meetings**.
2. **Prep Settings** — set the calendar ID, your email domain, a one-line description of what you sell, your WhatsApp number and your WhatsApp phone number ID.
3. **HubSpot** — connect an app token on **Look Up Contact in HubSpot**.
4. **Anthropic** — connect an account on **Claude Model**.
5. **WhatsApp Business Cloud** — connect an API credential on **Send Brief on WhatsApp**.
6. **Gmail** — connect an account on **Email the Same Brief**.
7. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **External only.** Internal stand-ups never get a brief.
- **Says "unknown".** The brief never fills gaps with guesses about a person or a deal.
- **One message a day.** All briefs arrive together, not one ping per meeting.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["Weekdays 7:30am<br/><small>scheduleTrigger</small>"])
    N1["Prep Settings<br/><small>set</small>"]
    N2["Get Today's Meetings<br/><small>googleCalendar</small>"]
    N3["External Meetings Only<br/><small>code</small>"]
    N4["Look Up Contact in HubSpot<br/><small>hubspot</small>"]
    N5["Fetch Company Website<br/><small>httpRequest</small>"]
    N6["Extract Website Text<br/><small>html</small>"]
    N7["Write Prep Brief with AI<br/><small>chainLlm</small>"]
    N8["Claude Model<br/><small>lmChatAnthropic</small>"]
    N9["Collect Briefs<br/><small>aggregate</small>"]
    N10["Send Brief on WhatsApp<br/><small>whatsApp</small>"]
    N11["Email the Same Brief<br/><small>gmail</small>"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
    N4 --> N5
    N5 --> N6
    N6 --> N7
    N7 --> N9
    N9 --> N10
    N9 --> N11
    N8 -.languageModel.-> N7

    class N0 trigger
    class N8 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
