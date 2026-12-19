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
   - *Unsubscribe:* **Valid Link?** (If) checks the token in the link → **Mark Unsubscribed** (Google Sheets, matched by token) → **Show Goodbye Page**. A link without a proper token gets **Show Broken Link Page**.
   - *Daily send:* **Load Topic Feeds** and **Load Subscribers** (Google Sheets) → **Group Due Readers by Topic** (Code; weekly readers only on Mondays) → **One Topic at a Time** (Loop) → **Read Topic Feed** (RSS) → **Pick Fresh Articles** (Code) → **Any News?** (If) → **Write Digest with AI** (Basic LLM Chain with **Claude Model**) → **One Email per Reader** (Code) → **Send Digest** (Gmail). When all topics are done, **Find Topics Without a Feed** and **Report Missing Feeds** mark the run as failed if a topic has readers but no feed.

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

## Error handling

- **Send Digest** has no automatic retry on purpose. A retry repeats the whole list, so some readers would get the same digest twice.
- The unsubscribe link stays open to everyone, because readers click it from their email. The 32-character token in each link is what protects it.
- A failed step stops the run and your error workflow tells you which step it was and why.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
