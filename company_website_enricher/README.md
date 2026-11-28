# Company Website Enricher

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Every weekday morning, new companies in a Google Sheet get a short profile from their own website: what they do, who they sell to, where they are, a contact email and their social links. Claude writes the profile; social links and emails are read straight from the page HTML.

Built for sales and growth teams who get a list of company names and websites and need to know who each one is before reaching out.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **Weekdays 8am** (Schedule) → **Enricher Settings** (Set) holds the sheet, how many companies to do per run, how many extra pages to read per site, and the Slack channel.
2. **Get Companies** (Google Sheets) → **Not Enriched Yet** (Filter: has a website, no status) → **Limit Per Run**.
3. **Loop Over Companies** (one at a time):
   - **Clean Website URL** (Set) adds `https://` and works out the domain.
   - **Fetch Homepage** (HTTP Request). If the site doesn't load after a retry, **Mark Unreachable** sets the row's status and the loop moves on.
   - **Find Key Pages** (Code) picks up to 3 same-site pages, ranked about → company → team → contact → imprint → careers.
   - **Fetch Key Pages** (HTTP Request) → **Combine Page Text** (Code) strips each page to plain text and pulls LinkedIn, X, Facebook, Instagram and YouTube links plus any email addresses from the HTML.
   - **Build Company Profile** (Basic LLM Chain with **Claude Model** and **Profile Schema**) returns what they do, industry, who they sell to, location, contact email, phone and a confidence level.
   - **Save Profile** (Google Sheets) writes everything back to the row, matched on the website.
4. When the loop is done, **Summarise Run** (Code) → **Post Run Summary** (Slack): how many were enriched or unreachable, with one line per company.

## Sample result

From a test run on n8n.io, using the real homepage, contact, imprint and careers pages fetched on 27 Nov 2026:

```json
{ "whatTheyDo": "n8n is an open-source workflow automation platform for building AI agents and workflows, with 500+ integrations and self-hosted or hosted deployment options.",
  "industry": "Software / AI workflow automation",
  "sellsTo": "Developers and businesses, including Fortune 500 companies, that build automated workflows and AI agents.",
  "location": "Berlin, Germany", "contactEmail": "partners@n8n.io", "phone": "", "confidence": "high" }
```

The HTML step found the LinkedIn, X and YouTube profiles; the location came from the imprint page.

## Setup (about 10 minutes)

1. **Google Sheet** — create a sheet named `Companies` with these columns: Company, Website, Status, What They Do, Industry, Sells To, Location, Contact Email, Phone, LinkedIn, X, Facebook, Instagram, YouTube, Pages Read, Enriched At. Fill in Company and Website; leave Status empty.
2. **Enricher Settings** — set the sheet ID, companies per run, extra pages per site and the Slack channel.
3. **Google Sheets** — connect an account on **Get Companies**, **Save Profile** and **Mark Unreachable**.
4. **Anthropic** — connect an account on **Claude Model**.
5. **Slack** — connect an account on **Post Run Summary**.
6. To redo a company, clear its Status cell.
7. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **A fixed path, not a wandering agent.** At most 4 pages per company, so cost and run time are predictable.
- **Links come from the HTML.** Social profiles and emails are copied from the page, so Claude can't make them up; Claude only summarises.
- **Status column is the queue.** Each company is done once; unreachable sites are marked instead of retried forever.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["Weekdays 8am<br/><small>scheduleTrigger</small>"])
    N1["Enricher Settings<br/><small>set</small>"]
    N2["Get Companies<br/><small>googleSheets</small>"]
    N3{{"Not Enriched Yet<br/><small>filter</small>"}}
    N4["Limit Per Run<br/><small>limit</small>"]
    N5["Summarise Run<br/><small>code</small>"]
    N6["Post Run Summary<br/><small>slack</small>"]
    N7["Clean Website URL<br/><small>set</small>"]
    N8["Fetch Homepage<br/><small>httpRequest</small>"]
    N9["Find Key Pages<br/><small>code</small>"]
    N10["Fetch Key Pages<br/><small>httpRequest</small>"]
    N11["Combine Page Text<br/><small>code</small>"]
    N12["Build Company Profile<br/><small>chainLlm</small>"]
    N13["Claude Model<br/><small>lmChatAnthropic</small>"]
    N14["Profile Schema<br/><small>outputParserStructured</small>"]
    N15["Save Profile<br/><small>googleSheets</small>"]
    N16["Loop Over Companies<br/><small>splitInBatches</small>"]
    N17["Mark Unreachable<br/><small>googleSheets</small>"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
    N4 --> N16
    N5 --> N6
    N7 --> N8
    N8 -->|success| N9
    N8 -->|error| N17
    N9 --> N10
    N10 --> N11
    N11 --> N12
    N12 --> N15
    N15 --> N16
    N16 -->|done| N5
    N16 -->|loop| N7
    N17 --> N16
    N13 -.languageModel.-> N12
    N14 -.outputParser.-> N12

    class N0 trigger
    class N13,N14 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
