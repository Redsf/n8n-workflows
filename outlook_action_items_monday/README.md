# Outlook Action Items to monday.com

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Claude reads each new Outlook email, finds only the things you personally need to do, and creates a monday.com item for each one, with the due date when the email gives one. You get a Slack note listing what was added.

Built for managers whose to-do list lives in their inbox and who already plan work in monday.com.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **New Outlook Email** (Microsoft Outlook Trigger, every 5 minutes, unread mail) → **Task Settings** (Set) holds the board, group, column IDs, your name and Slack channel.
2. **Clean Email** (Set) strips HTML from the body.
3. **Find Action Items with AI** (Basic LLM Chain with **Claude Model** and **Task Schema**) lists tasks for you only, each with a verb-first title, a due date resolved against the received date (only if the email gives one), priority and notes. FYIs and other people's tasks are ignored.
4. **Any Tasks?** (If) → **One Item per Task** (Split Out) → **Create monday Item** (date and notes columns, with a link back to the email) → **Collect New Items** → **Tell Owner on Slack**.

## Sample output

From a test run with a sample renewal email received on Wednesday 25 Nov that asks for the contract "by this Friday":

```json
{ "tasks": [
  { "title": "Send signed Acme renewal contract to Dana", "dueDate": "2026-11-27", "priority": "high" },
  { "title": "Confirm 2027 pricing includes analytics add-on", "dueDate": "", "priority": "medium" } ] }
```

The FYI about the client's office move was correctly ignored.

## Setup (about 15 minutes)

1. **Task Settings** — set the monday board ID, group ID, the IDs of your date and text columns, your name and the Slack channel.
2. **Microsoft Outlook** — connect an account on **New Outlook Email**.
3. **monday.com** — connect an API token on **Create monday Item**.
4. **Anthropic** — connect an account on **Claude Model**.
5. **Slack** — connect an account on **Tell Owner on Slack**.
6. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Your tasks only.** Requests aimed at other people and FYIs don't clutter the board.
- **Dates are never guessed.** Relative dates are resolved against when the email arrived; no date means no date.
- **Every item links back** to the original email.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["New Outlook Email<br/><small>microsoftOutlookTrigger</small>"])
    N1["Task Settings<br/><small>set</small>"]
    N2["Clean Email<br/><small>set</small>"]
    N3["Find Action Items with AI<br/><small>chainLlm</small>"]
    N4["Claude Model<br/><small>lmChatAnthropic</small>"]
    N5["Task Schema<br/><small>outputParserStructured</small>"]
    N6{{"Any Tasks?<br/><small>if</small>"}}
    N7["One Item per Task<br/><small>splitOut</small>"]
    N8["Create monday Item<br/><small>mondayCom</small>"]
    N9["Collect New Items<br/><small>aggregate</small>"]
    N10["Tell Owner on Slack<br/><small>slack</small>"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N6
    N6 --> N7
    N7 --> N8
    N8 --> N9
    N9 --> N10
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
