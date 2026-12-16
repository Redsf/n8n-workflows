# Study Pack Generator (Google Drive)

<!-- CANVAS:START -->
![Workflow canvas](canvas.png)
<!-- CANVAS:END -->

Drop a PDF of course material into a Google Drive folder and get back a Google Doc study pack: a summary, notes for each section, key terms, and a self-test with the answers at the end.

Built for students, tutors and training teams who want revision material from any chapter or handout in minutes.

> **Reference build.** Designed and built by Redowan Ahmed Farhan. Credential-free: connect your own accounts.

## What it does

1. **New File in Study Folder** (Google Drive Trigger) checks a folder every 5 minutes, and **Study Pack Settings** (Set) holds the output folder, your email, the quiz size and a length cap.
2. **Is it a PDF?** (If) ignores other files. **Download PDF** (Google Drive) → **Read PDF Text** (Extract from File).
3. **Prepare Source Text** (Set) cleans and caps the text. **Readable Text?** (If) sends scanned PDFs to **Email Scanned PDF Notice** (Gmail) instead of asking the AI to guess.
4. **Write Study Pack with AI** (Basic LLM Chain with **Claude Model** and **Study Pack Schema**) returns a title, summary, section notes, key terms and multiple-choice questions with explanations, using only the material.
5. **Build Study Doc Text** (Code) lays it out with answers at the end, then **Create Study Doc** and **Fill Study Doc** (Google Docs) and **Email Study Pack Link** (Gmail).

## Sample output

From a test run on a short photosynthesis chapter, an excerpt of the Doc:

```text
The Calvin cycle
  • It happens in the stroma.
  • RuBisCO fixes carbon dioxide onto RuBP.
...
Self-test
2. Which result would you expect if the light-dependent reactions stopped working but carbon dioxide was plentiful?
   A) The Calvin cycle would run faster
   B) The Calvin cycle would slow because ATP and NADPH would not be supplied
...
Answers
2. The Calvin cycle would slow because ATP and NADPH would not be supplied - The Calvin cycle needs the ATP and NADPH made in the light-dependent reactions to make glucose.
```

## Setup (about 10 minutes)

1. **Study Pack Settings** — set the output folder ID, your email, the number of quiz questions (default 8) and the length cap.
2. **Google Drive** — connect an account on the trigger and **Download PDF**, and pick the folder to watch.
3. **Google Docs** — connect an account on **Create Study Doc** and **Fill Study Doc**.
4. **Gmail** — connect an account on both email nodes.
5. **Anthropic** — connect an account on **Claude Model**.
6. **Error handling:** import [Workflow Error Handler](../workflow_error_handler) first, then select it under *Workflow settings → Error workflow* (shipped as `REPLACE_WITH_ERROR_WORKFLOW_ID`).

## Design choices

- **Only from the material.** No outside facts, so notes match what will be examined.
- **Quiz first, answers last.** The doc works as a real self-test.
- **Scans fail loudly.** You get an email saying why, not an empty or invented pack.

---

<!-- ARCHITECTURE:START -->
## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="architecture-dark.svg">
  <img alt="Architecture diagram" src="architecture.svg">
</picture>

> Pill = trigger, diamond or hexagon = decision. AI models, memory and tools are listed inside the step that uses them. Dashed lines go back round a loop.
<!-- ARCHITECTURE:END -->
