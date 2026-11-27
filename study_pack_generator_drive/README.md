# Study Pack Generator (Google Drive)

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Drop a PDF of course material into a Google Drive folder and get back a Google Doc study pack: a summary, notes for each section, key terms, and an 8-question self-test with the answers at the end.

Built for students, tutors and training teams who want revision material from any chapter or handout in minutes.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **New File in Study Folder** (Google Drive Trigger) checks a folder every 5 minutes. **Is it a PDF?** ignores other files.
2. **Download PDF** (Google Drive) → **Read PDF Text** (Extract from File).
3. **Prepare Source Text** (Code) cleans the text and caps very long files. **Readable Text?** sends scanned PDFs (no selectable text) to **Tell Me It Is Scanned** (Gmail) instead of asking the AI to guess.
4. **Write Study Pack** (Information Extractor, **Claude (Tutor)**) returns a title, summary, sections with notes, key terms and 8 multiple-choice questions with explanations, using only the material.
5. **Format Study Doc** (Code) lays it out as plain text, with answers kept at the end.
6. **Create Study Doc** and **Write Pack into Doc** (Google Docs), then **Email Study Pack Link** (Gmail).
7. **On Workflow Error** → **Describe Failure** → **Alert Ops on Slack**.

## Sample output

From a test run on a short photosynthesis chapter, an excerpt of the Doc:

```text
The two stages of photosynthesis
  • Light-dependent reactions happen in the thylakoid membranes.
  • In these, light splits water (photolysis), releasing oxygen as a by-product.
  ...
Self-test
4. A plant in dim light is given more light and its rate rises, then levels off. What is the best explanation?
   A) Light stopped being absorbed by chlorophyll
   B) Another factor became limiting
   ...
Answers
4. Another factor became limiting - Increasing light raises the rate only until another factor, such as CO2 or temperature, becomes limiting.
```

## Setup (about 10 minutes)

1. **Google Drive:** connect an account on the trigger and **Download PDF**; set the watched folder (`REPLACE_WITH_FOLDER_ID`).
2. **Google Docs:** connect an account on both Docs nodes; set the output folder on **Create Study Doc**.
3. **Gmail:** connect an account and put your address on both email nodes.
4. **Claude:** connect an Anthropic account on **Claude (Tutor)**.

## Design choices

- **Only from the material.** No outside facts, so notes match what will be examined.
- **Quiz first, answers last.** The doc works as a real self-test.
- **Scans fail loudly.** You get an email saying why, not an empty or invented pack.
- **Errors in the same workflow.**

---

<!-- ARCHITECTURE:START -->
## Architecture

```mermaid
flowchart LR
    subgraph G0 ["New File in Study Folder"]
        N0(["New File in Study Folder<br/><small>googleDriveTrigger</small>"])
        N1{{"Is it a PDF?<br/><small>if</small>"}}
        N2["Download PDF<br/><small>googleDrive</small>"]
        N3["Read PDF Text<br/><small>extractFromFile</small>"]
        N4["Prepare Source Text<br/><small>code</small>"]
        N5{{"Readable Text?<br/><small>if</small>"}}
        N6["Write Study Pack<br/><small>informationExtractor</small>"]
        N7["Claude (Tutor)<br/><small>lmChatAnthropic</small>"]
        N8["Format Study Doc<br/><small>code</small>"]
        N9["Create Study Doc<br/><small>googleDocs</small>"]
        N10["Write Pack into Doc<br/><small>googleDocs</small>"]
        N11["Email Study Pack Link<br/><small>gmail</small>"]
        N12["Tell Me It Is Scanned<br/><small>gmail</small>"]
    end
    subgraph G1 ["Error handling"]
        N13(["On Workflow Error<br/><small>errorTrigger</small>"])
        N14["Describe Failure<br/><small>code</small>"]
        N15["Alert Ops on Slack<br/><small>slack</small>"]
    end
    N0 --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
    N4 --> N5
    N5 -->|true| N6
    N5 -->|false| N12
    N6 --> N8
    N8 --> N9
    N9 --> N10
    N10 --> N11
    N13 --> N14
    N14 --> N15
    N7 -.languageModel.-> N6

    class N0 trigger
    class N13 errorPath
    class N7 aiSubnode
    classDef trigger stroke-width:3px
    classDef aiSubnode stroke-dasharray:5 3
    classDef errorPath stroke-width:3px,stroke-dasharray:2 2
    classDef disabled stroke-dasharray:1 4,opacity:0.45
```

> Shapes: rounded = trigger, hexagon = branch point. Dashed borders mark AI sub-nodes; dotted edges are the model, memory and tool connections feeding an agent. Faded nodes are disabled in this export.
<!-- ARCHITECTURE:END -->
