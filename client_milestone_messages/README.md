# Client Birthday & Home Anniversary Messages

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Every morning it checks your client list for birthdays and home (or policy) anniversaries, has Claude write a short personal note for each one, then sends it by email and text and logs it.

Built for realtors, mortgage brokers, insurance agents and financial advisors who live on repeat business and referrals.

## What it does

1. **Daily 8 AM** (Schedule Trigger) starts the run, and **Message Settings** (Set) holds your business name, default agent and SMS number.
2. **Read Client List** (Google Sheets) reads every client.
3. **Find Milestones Today** (Code) keeps clients whose birthday or closing date falls on today, and works out how many years it has been.
4. **Write Personal Message** (Basic LLM Chain, with **Claude Model** and **Output Schema**) writes a subject, a short email and a text in the agent's voice.
5. **Send Email** (Gmail) and **Send Text** (Twilio) deliver it. Clients without a phone number skip the text.
6. **Log Message** (Google Sheets) records what was sent on the `Messages` tab.

## Sample request

Not applicable — this workflow runs on a schedule and reads from a Google Sheet of past clients rather than an inbound request.

## Setup (about 10 minutes)

1. **Google Sheets** — connect an account on **Read Client List** and **Log Message**, and replace the placeholder document ID (`REPLACE_WITH_SPREADSHEET_ID`) with a sheet with a client tab (`name`, `email`, `phone`, `birthday`, `closeDate`, `propertyAddress`, `agent`, `notes`) and a `Messages` tab. Dates use `YYYY-MM-DD`.
2. **Message Settings** — set your business name, agent name and Twilio number.
3. **Anthropic** — connect an account on **Claude Model**.
4. **Gmail** — connect an account on **Send Email**.
5. **Twilio** — connect an account on **Send Text**. Clients without a phone number only get the email.
6. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Error handling

- If a text fails, the other clients still get theirs and every message is logged. **Report Failed Texts** then marks the run as failed, so your error workflow tells you.
- The send steps have no automatic retry on purpose. A retry repeats the whole list, so people who already got the message would get it twice.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
