# RFP Response Drafter

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Upload an RFP or supplier questionnaire as a PDF. Claude lists every question in order, drafts each answer only from your capability library, flags anything the library can't support, and writes the first-draft response into a Google Doc for the bid team.

Built for small B2B teams that answer the same security, company and service questions in every tender.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **RFP Upload Form** (n8n Form: PDF, client, deadline) → **RFP Settings** (Set) holds your company name, capability library doc, output folder, Slack channel and question cap.
2. **Read RFP Text** (Extract from File) → **Load Capability Library** (Google Docs).
3. **List Questions with AI** (Basic LLM Chain with **Claude Model** and **Question List Schema**) extracts every question in order with the RFP's own numbering, skipping bidder instructions.
4. **One Item per Question** (Split Out) → **Answer Question with AI** (Basic LLM Chain with **Claude Answer Model** and **Answer Schema**) writes a 60–150 word answer from the library only, with a confidence level and a short note on any gap.
5. **Build Response Draft** (Code) puts a *Needs attention* list first, then answers grouped by section.
6. **Create Response Doc** and **Fill Response Doc** (Google Docs) → **Tell Bid Team** (Slack).

## Sample output

From a test run with a 5-question healthcare RFP and a short capability library, the top of the draft:

```text
5 questions, 4 need attention.

NEEDS ATTENTION
• 3.2 Do you hold ISO 27001 certification? Provide the certificate.
  Gap: We cannot provide an ISO 27001 certificate because certification has not yet been achieved.
...
3.2 Do you hold ISO 27001 certification? Provide the certificate.
We do not currently hold ISO 27001 certification, so we have no certificate to provide. Our ISO 27001 audit is scheduled for Q2 2027. In the meantime, we are Cyber Essentials Plus certified...
```

## Setup (about 15 minutes)

1. **Capability library** — one Google Doc with your company facts, security, certifications, support terms and case studies. Put its URL in **RFP Settings**.
2. **RFP Settings** — also set your company name, the output folder ID and the Slack channel.
3. **Google Docs** — connect an account on **Load Capability Library**, **Create Response Doc** and **Fill Response Doc**.
4. **Anthropic** — connect an account on **Claude Model** and **Claude Answer Model**.
5. **Slack** — connect an account on **Tell Bid Team**.
6. **Error handling** — import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Never invents credentials.** Certifications, clients and numbers come only from the library; missing ones become gaps.
- **Gaps first.** The bid team sees what needs a person before reading the rest.
- **One question at a time.** Each answer gets the full library and focused attention.

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart TD
    N0(["RFP Upload Form<br/><small>formTrigger</small>"])
    N1["RFP Settings<br/><small>set</small>"]
    N2["Read RFP Text<br/><small>extractFromFile</small>"]
    N3["Load Capability Library<br/><small>googleDocs</small>"]
    N4["List Questions with AI<br/><small>chainLlm</small>"]
    N5["Claude Model<br/><small>lmChatAnthropic</small>"]
    N6["Question List Schema<br/><small>outputParserStructured</small>"]
    N7["One Item per Question<br/><small>splitOut</small>"]
    N8["Answer Question with AI<br/><small>chainLlm</small>"]
    N9["Claude Answer Model<br/><small>lmChatAnthropic</small>"]
    N10["Answer Schema<br/><small>outputParserStructured</small>"]
    N11["Build Response Draft<br/><small>code</small>"]
    N12["Create Response Doc<br/><small>googleDocs</small>"]
    N13["Fill Response Doc<br/><small>googleDocs</small>"]
    N14["Tell Bid Team<br/><small>slack</small>"]
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
    N4 --> N7
    N7 --> N8
    N8 --> N11
    N11 --> N12
    N12 --> N13
    N13 --> N14
    N5 -.languageModel.-> N4
    N6 -.outputParser.-> N4
    N9 -.languageModel.-> N8
    N10 -.outputParser.-> N8

    class N0 trigger
    class N5,N6,N9,N10 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
