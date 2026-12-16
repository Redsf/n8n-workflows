# LinkedIn Comment Responder

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

A scheduled workflow that polls a specific LinkedIn post for new comments, drafts an AI reply to each one, posts the reply back to LinkedIn, and logs every exchange to Google Sheets.

Built for creators and thought leaders who post regularly on LinkedIn and want to keep engagement high by replying to every comment without manually checking the post throughout the day.

## What it does

1. **Schedule Trigger** runs every 15 minutes, and **Post Settings** (Set) holds the post, your LinkedIn ID and your voice.
2. **Fetch LinkedIn Comments** → **Split Comments** load the comments on that post.
3. **Only New Comments** (Code) remembers what was handled and skips your own comments, so nobody gets two replies.
4. **Extract Comment Data** → **AI Agent** (**Groq Chat Model**) writes a reply of one or two sentences. For complaints, spam or anything only you can know, it answers SKIP.
5. **Prepare Reply Data** → **Safe to Reply?** lets real replies through to **Post Reply to LinkedIn**.
6. **Log to Google Sheets** saves every comment, including the skipped ones for you to answer.

## Setup (about 15 minutes)

1. **LinkedIn** — connect LinkedIn OAuth2 on **Fetch LinkedIn Comments** and **Post Reply to LinkedIn**. Your LinkedIn app needs permission to read and write comments.
2. **Post Settings** — fill in the post ID, your person ID and your voice.
3. **Groq** — add your API key on **Groq Chat Model**.
4. **Google Sheets** — connect an account on **Log to Google Sheets** and pick your spreadsheet.
5. **Slack** — replace the placeholder webhook URL in **Slack Error Alert**.

## Error handling

**Error Trigger** → **Slack Error Alert** posts failures to Slack once the webhook URL is set.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart LR
    subgraph G0 ["Schedule Trigger"]
        N0(["Schedule Trigger<br/><small>scheduleTrigger</small>"])
        N1["Fetch LinkedIn Comments<br/><small>httpRequest</small>"]
        N2["Split Comments<br/><small>splitOut</small>"]
        N3["Extract Comment Data<br/><small>set</small>"]
        N4["Prepare Reply Data<br/><small>set</small>"]
        N5["Post Reply to LinkedIn<br/><small>httpRequest</small>"]
        N6["Log to Google Sheets<br/><small>googleSheets</small>"]
        N9["AI Agent<br/><small>agent</small>"]
        N10["Groq Chat Model<br/><small>lmChatGroq</small>"]
        N11["Post Settings<br/><small>set</small>"]
        N12["Only New Comments<br/><small>code</small>"]
        N13{{"Safe to Reply?<br/><small>if</small>"}}
    end
    subgraph G1 ["Error handling"]
        N7["Slack Error Alert<br/><small>httpRequest</small>"]
        N8(["Error Trigger<br/><small>errorTrigger</small>"])
    end
    N0 --> N11
    N1 --> N2
    N2 --> N12
    N3 --> N9
    N4 --> N13
    N5 --> N6
    N8 --> N7
    N9 --> N4
    N11 --> N1
    N12 --> N3
    N13 -->|true| N5
    N13 -->|false| N6
    N10 -.languageModel.-> N9

    class N0 trigger
    class N8 errorPath
    class N10 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
