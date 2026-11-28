# Topic Digest Subscriptions

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

A complete small newsletter service in one flow: a sign-up form, a one-click unsubscribe link, and a 7am job that reads each topic's RSS feed, has Claude write one short digest per topic, and emails it to every reader who is due.

Built for creators, agencies and communities who want a curated topic digest without paying for a newsletter platform.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. Three entry points feed one flow: **Subscribe Form** (n8n Form), **Unsubscribe Link** (Webhook) and **Every Morning 7am** (Schedule). **Digest Settings** (Set) holds the sheet ID, unsubscribe URL and article cap, and notes which entry started the run.
2. **Route by Entry** (Switch) sends each run to its branch:
   - *Sign-up:* **Clean Sign-up** (Code) normalises the email and creates a random unsubscribe token → **Save Subscriber** (Google Sheets, update by email) → **Send Welcome Email** (Gmail).
   - *Unsubscribe:* **Mark Unsubscribed** (Google Sheets, matched by token) → **Show Goodbye Page**.
   - *Daily send:* **Load Topic Feeds** and **Load Subscribers** (Google Sheets) → **Group Due Readers by Topic** (Code; weekly readers only on Mondays) → **One Topic at a Time** (Loop) → **Read Topic Feed** (RSS) → **Pick Fresh Articles** (Code) → **Any News?** (If) → **Write Digest with AI** (Basic LLM Chain with **Claude Model**) → **One Email per Reader** (Code) → **Send Digest** (Gmail).

## Sample digest

From a test run against a live AI news feed (one active reader; an unsubscribed reader was skipped):

```html
<h3>AI Digest</h3>
<p>Here are four AI stories getting attention on Hacker News today.</p>
<ul>
  <li><a href="https://janlukas.blog/posts/ai-self-hosting">AI made self-hosting fun again</a>: It's the most-discussed item here, ...</li>
  ...
</ul>
```

## Setup (about 15 minutes)

1. **Digest Settings** — set the sheet ID, your unsubscribe URL (`https://YOUR-N8N/webhook/digest-unsubscribe`) and the article cap.
2. **Google Sheets** — tabs `Subscribers` (`Email, Topic, Frequency, Status, Token, Subscribed At`) and `Topics` (`Topic, Feed URL`). Keep the form's topic list and the `Topics` tab in sync.
3. **Gmail** — connect an account on **Send Welcome Email** and **Send Digest**. For larger lists, swap in your email provider.
4. **Anthropic** — connect an account on **Claude Model**.
5. **Error handling:** import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **One AI call per topic, not per reader.** Cost stays flat as the list grows.
- **Unguessable unsubscribe links.** Tokens, not email addresses, in every link.
- **Quiet days are skipped.** No news, no email.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["Subscribe Form<br/><small>formTrigger</small>"])
    N1["Digest Settings<br/><small>set</small>"]
    N2(["Unsubscribe Link<br/><small>webhook</small>"])
    N3(["Every Morning 7am<br/><small>scheduleTrigger</small>"])
    N4{{"Route by Entry<br/><small>switch</small>"}}
    N5["Clean Sign-up<br/><small>code</small>"]
    N6["Save Subscriber<br/><small>googleSheets</small>"]
    N7["Send Welcome Email<br/><small>gmail</small>"]
    N8["Mark Unsubscribed<br/><small>googleSheets</small>"]
    N9(["Show Goodbye Page<br/><small>respondToWebhook</small>"])
    N10["Load Topic Feeds<br/><small>googleSheets</small>"]
    N11["Load Subscribers<br/><small>googleSheets</small>"]
    N12["Group Due Readers by Topic<br/><small>code</small>"]
    N13["Read Topic Feed<br/><small>rssFeedRead</small>"]
    N14["Pick Fresh Articles<br/><small>code</small>"]
    N15{{"Any News?<br/><small>if</small>"}}
    N16["Write Digest with AI<br/><small>chainLlm</small>"]
    N17["Claude Model<br/><small>lmChatAnthropic</small>"]
    N18["One Email per Reader<br/><small>code</small>"]
    N19["Send Digest<br/><small>gmail</small>"]
    N20["One Topic at a Time<br/><small>splitInBatches</small>"]
    N0 --> N1
    N1 --> N4
    N2 --> N1
    N3 --> N1
    N4 -->|Sign-up| N5
    N4 -->|Unsubscribe| N8
    N4 -->|Daily send| N10
    N5 --> N6
    N6 --> N7
    N8 --> N9
    N10 --> N11
    N11 --> N12
    N12 --> N20
    N13 --> N14
    N14 --> N15
    N15 -->|true| N16
    N15 -->|false| N20
    N16 --> N18
    N18 --> N19
    N19 --> N20
    N20 -->|loop| N13
    N17 -.languageModel.-> N16

    class N0,N2,N3,N9 trigger
    class N17 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
