# Zoom Meeting Follow-up to ClickUp

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

When Zoom finishes a meeting's transcript, Claude writes short minutes, lists the decisions, and turns every action item someone took on into a ClickUp task. A recap with links to the new tasks goes to Slack.

Built for agencies and client teams who run several calls a day and lose follow-ups between meetings.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Zoom Event** (Webhook) receives Zoom events. Zoom signs every call: **Read Raw Body**, **Work Out Signature** (Crypto) and **Really from Zoom?** (If) check that signature, and anyone else gets a 401. **Meeting Settings** (Set) holds the ClickUp team, space, list and Slack channel.
2. **Route Zoom Event** (Switch):
   - *Zoom check:* **Sign Zoom Challenge** (Crypto, HMAC-SHA256 with your Zoom secret token stored as a credential) → **Answer Zoom Check**, so Zoom can verify the endpoint.
   - *Transcript ready:* **Acknowledge Zoom** replies at once, **Skip Repeat Meeting** (Remove Duplicates) drops a transcript that Zoom sends twice, then **Download Transcript** (HTTP Request) → **Clean Transcript** (Code turns WebVTT into `Speaker: text` lines).
   - *Other event:* **Ignore Other Events**.
3. **Write Minutes with AI** (Basic LLM Chain with **Claude Model** and **Minutes Schema**) returns a summary, decisions and action items with owner, due date (only if one was said) and priority.
4. **One Item per Action** (Split Out) → **Create ClickUp Task** → **Collect Created Tasks** (Aggregate) → **Post Recap to Slack**.

## Sample output

From a test run with a short sample transcript (meeting on 26 Nov):

```json
{ "decisions": ["Go-live moves to 15 December."],
  "actionItems": [
    { "task": "Send the data export to the team", "owner": "Dana Cole", "dueDate": "2026-12-04", "priority": 2 },
    { "task": "Set up the staging workspace", "owner": "Tom Reyes", "dueDate": "", "priority": 3 },
    { "task": "Send everyone the revised timeline", "owner": "Priya Shah", "dueDate": "2026-11-27", "priority": 3 } ] }
```

## Setup (about 20 minutes)

1. **Zoom app** — in the Zoom App Marketplace create a webhook-only app, subscribe to *Recording → Transcript files have completed*, and set the endpoint to this workflow's production URL. Turn on cloud recording with audio transcripts.
2. **Zoom secret token** — create a *Crypto* credential holding the app's secret token and connect it on **Work Out Signature** and **Sign Zoom Challenge**.
3. **Meeting Settings** — set your ClickUp team, space and list IDs and the Slack channel.
4. **ClickUp** — connect an API token on **Create ClickUp Task**.
5. **Anthropic** — connect an account on **Claude Model**.
6. **Slack** — connect an account on **Post Recap to Slack**.
7. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Only real commitments become tasks.** Owners and dates are taken from what was said, never invented.
- **Zoom's handshake handled properly.** The webhook check is signed with the official Crypto node, with the secret kept in a credential.
- **Reply first, work after.** Zoom gets its response immediately; the AI work happens afterwards.

## Error handling

- **Create ClickUp Task** has no automatic retry on purpose. A retry repeats the whole list, so some tasks would be created twice.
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
