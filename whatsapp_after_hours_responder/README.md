# WhatsApp After-Hours Responder

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

During opening hours, new WhatsApp messages go straight to your team on Slack. After hours, a Claude assistant answers from your FAQ sheet, and a note is left in Slack so staff can follow up in the morning.

Built for small businesses that get WhatsApp questions at night and don't want customers waiting until morning for simple answers.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **New WhatsApp Message** (WhatsApp Trigger) → **Business Settings** (Set) holds the business name, timezone, opening hours and days, FAQ sheet and staff channel.
2. **Is it a Text Message?** (If) skips status updates, images and other non-text events.
3. **Check Opening Hours** (Set) works out the local time in your timezone → **Open Now?** (If).
4. Open: **Pass to Staff on Slack** posts the message so a person replies.
5. Closed: **After-Hours Assistant** (AI Agent with **Claude Model**, **Chat Memory** per phone number and the **Look Up FAQ** Google Sheets tool) answers only from the FAQ. It never invents prices or promises and never takes payments or bookings.
6. **Send WhatsApp Reply** → **Leave Note for Morning** (Slack) with the question and the answer sent.

## Sample result

From a test run at 12:56 UTC on a Friday, with opening hours set so the business was closed. Message: "Hi, do you deliver to Leeds and how much is delivery?"

> Hi Aisha! Yes, we deliver across England, Scotland and Wales, so Leeds is covered. Standard delivery is £3.95, and it's free on orders over £40. Next-day delivery is £6.95. If you have any other questions, the team will be glad to help when they open at 9:00.

Every figure came from the sample FAQ sheet.

## Setup (about 15 minutes)

1. **WhatsApp Business Cloud** — connect a WhatsApp Trigger credential on **New WhatsApp Message** and an API credential on **Send WhatsApp Reply**.
2. **Business Settings** — set your business name, WhatsApp phone number ID, timezone, opening hours, open weekdays (1 = Monday), FAQ sheet ID and Slack channel.
3. **FAQ sheet** — a Google Sheet with `question` and `answer` columns; connect Google Sheets on **Look Up FAQ**.
4. **Anthropic** — connect an account on **Claude Model**.
5. **Slack** — connect an account on **Pass to Staff on Slack** and **Leave Note for Morning**.
6. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **People first.** During opening hours the bot stays out of the way.
- **FAQ only.** The assistant answers from your sheet, so updating an answer is a spreadsheet edit.
- **Nothing slips.** Every after-hours conversation leaves a Slack note for the morning.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["New WhatsApp Message<br/><small>whatsAppTrigger</small>"])
    N1["Business Settings<br/><small>set</small>"]
    N2{{"Is it a Text Message?<br/><small>if</small>"}}
    N3["Check Opening Hours<br/><small>set</small>"]
    N4{{"Open Now?<br/><small>if</small>"}}
    N5["Pass to Staff on Slack<br/><small>slack</small>"]
    N6["After-Hours Assistant<br/><small>agent</small>"]
    N7["Claude Model<br/><small>lmChatAnthropic</small>"]
    N8["Chat Memory<br/><small>memoryBufferWindow</small>"]
    N9["Look Up FAQ<br/><small>googleSheetsTool</small>"]
    N10["Send WhatsApp Reply<br/><small>whatsApp</small>"]
    N11["Leave Note for Morning<br/><small>slack</small>"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
    N4 -->|true| N5
    N4 -->|false| N6
    N6 --> N10
    N10 --> N11
    N7 -.languageModel.-> N6
    N8 -.memory.-> N6
    N9 -.tool.-> N6

    class N0 trigger
    class N7,N8,N9 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
