# Topic Digest Subscriptions

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

A complete small newsletter service in one workflow: a sign-up form, a one-click unsubscribe link, and a 7am job that reads each topic's RSS feed, has Claude write one short digest per topic, and emails it to every reader who is due.

Built for creators, agencies and communities who want a curated topic digest without paying for a newsletter platform.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

**Sign-up**
1. **Subscribe Form** (n8n Form): email, topic, daily or weekly.
2. **Clean Sign-up** (Code) normalises the email and creates a random unsubscribe token.
3. **Save Subscriber** (Google Sheets, append or update by email) → **Send Welcome Email** (Gmail).

**Unsubscribe**
4. **Unsubscribe Link** (Webhook, GET) → **Mark Unsubscribed** (Google Sheets, matched by token) → **Show Goodbye Page**.

**Daily send**
5. **Every Morning 7am** (Schedule) → **Load Topic Feeds** and **Load Subscribers** (Google Sheets, once each).
6. **Group Due Readers by Topic** (Code): active readers only; weekly readers only on Mondays (with a 7-day look-back).
7. **One Topic at a Time** (Loop) → **Read Topic Feed** (RSS) → **Pick Fresh Articles** (Code, up to 8 recent items) → **Any News?**
8. **Write Digest** (Basic LLM Chain, **Claude (Editor)**) writes the HTML digest once per topic → **One Email per Reader** (Code, adds each reader's own unsubscribe link) → **Send Digest** (Gmail).
9. **On Workflow Error** → **Describe Failure** → **Alert Ops on Slack**.

## Sample digest

From a test run against a live AI news feed (two active readers, one unsubscribed reader skipped):

```html
<h3>AI Digest</h3>
<p>Here are five AI stories getting attention on Hacker News today.</p>
<ul>
  <li><a href="https://janlukas.blog/posts/ai-self-hosting">AI made self-hosting fun again</a>: This was the most discussed piece here, ...</li>
  ...
</ul>
```

## Setup (about 15 minutes)

1. **Google Sheets:** one spreadsheet with tabs `Subscribers` (`Email, Topic, Frequency, Status, Token, Subscribed At`) and `Topics` (`Topic, Feed URL`). Put its ID on all Sheets nodes.
2. **Topics:** keep the form's dropdown options and the `Topics` tab in sync.
3. **Links:** replace `YOUR-N8N` with your n8n address in **Send Welcome Email** and **One Email per Reader**.
4. **Gmail**, **Claude** and **Slack:** connect accounts. For larger lists, swap Gmail for your SMTP or email provider.

## Design choices

- **One AI call per topic, not per reader.** Cost stays flat as the list grows.
- **Unguessable unsubscribe links.** Tokens, not email addresses, in every link.
- **Quiet days are skipped.** No news, no email.
- **Errors in the same workflow.**

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart LR
    subgraph G0 ["Subscribe Form"]
        N0(["Subscribe Form<br/><small>formTrigger</small>"])
        N1["Clean Sign-up<br/><small>code</small>"]
        N2["Save Subscriber<br/><small>googleSheets</small>"]
        N3["Send Welcome Email<br/><small>gmail</small>"]
    end
    subgraph G1 ["Unsubscribe Link / Show Goodbye Page"]
        N4(["Unsubscribe Link<br/><small>webhook</small>"])
        N5["Mark Unsubscribed<br/><small>googleSheets</small>"]
        N6(["Show Goodbye Page<br/><small>respondToWebhook</small>"])
    end
    subgraph G2 ["Every Morning 7am"]
        N7(["Every Morning 7am<br/><small>scheduleTrigger</small>"])
        N8["Load Topic Feeds<br/><small>googleSheets</small>"]
        N9["Load Subscribers<br/><small>googleSheets</small>"]
        N10["Group Due Readers by Topic<br/><small>code</small>"]
        N11["Read Topic Feed<br/><small>rssFeedRead</small>"]
        N12["Pick Fresh Articles<br/><small>code</small>"]
        N13{{"Any News?<br/><small>if</small>"}}
        N14["Write Digest<br/><small>chainLlm</small>"]
        N15["Claude (Editor)<br/><small>lmChatAnthropic</small>"]
        N16["One Email per Reader<br/><small>code</small>"]
        N17["Send Digest<br/><small>gmail</small>"]
        N18["One Topic at a Time<br/><small>splitInBatches</small>"]
    end
    subgraph G3 ["Error handling"]
        N19(["On Workflow Error<br/><small>errorTrigger</small>"])
        N20["Describe Failure<br/><small>code</small>"]
        N21["Alert Ops on Slack<br/><small>slack</small>"]
    end
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N4 --> N5
    N5 --> N6
    N7 --> N8
    N8 --> N9
    N9 --> N10
    N10 --> N18
    N11 --> N12
    N12 --> N13
    N13 -->|true| N14
    N13 -->|false| N18
    N14 --> N16
    N16 --> N17
    N17 --> N18
    N18 -->|loop| N11
    N19 --> N20
    N20 --> N21
    N15 -.languageModel.-> N14

    class N0,N4,N6,N7 trigger
    class N19 errorPath
    class N15 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
