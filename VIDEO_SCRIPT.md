# LaneSure video script (target 9:30, hard cap 10:00)

**[ANIMATE]** = make in Claude Motion. **[RECORD]** = real screen recording (QuickTime or Cmd+Shift+5, 1080p, browser zoom 125 to 150%).
The judges require the live walkthrough and D9 to be real recordings (`hackathon/VIDEO.md`), so do not animate part 3.
Words in [brackets] are yours to fill. Keep only claims that are true for you.

Before recording: close `TEST_INPUTS.md` and `app/.env`; log in to the staff desk off camera; open the live site once so it is warm.

---

## Part 1. How I built it (0:00 to 2:00)

### 1A. Title (0:00 to 0:15) [ANIMATE]
> Motion prompt: "Clean title card, white and deep blue. 'LaneSure claims desk' fades in, then 'A read-only assistant for motor insurance claims', then 'FDE Academy Hackathon RAGnarök, Goa, December 2026'. 15 seconds."

**Say:** "Hi, I'm Vivek. This is LaneSure, a claims assistant that answers from documents and a database, shows its source, and can never change a record."

### 1B. The first hour (0:15 to 0:50) [ANIMATE]
> Motion prompt: "Icons of files drop into a folder one by one: PDF, scan, handwritten note, spreadsheet, Word, audio, database. Three warning tags then appear: 'hidden text', 'old versions', 'instructions aimed at AI'. 35 seconds."

**Say:** "I started by reading the brief, the API and the data notes. The data room is messy on purpose: scans, a handwritten note, a recorded call, drafts, old wordings and other insurers' papers. Three things shaped my plan. The right rule depends on the date the policy started. Money has to be exact to the rupee. And some files try to mislead."

### 1C. Order of work (0:50 to 1:20) [RECORD: terminal, `git log --reverse --oneline`]
**Say:** "I planned first: agent roles, approval gates, an architecture and a review of it. Then I built in this order: the response contract and access rules, the payment calculator, retrieval with citations, then the hard formats, deployment and documents. Most of the code arrives in one large commit in the morning, so the history shows milestones more than every step."

### 1D. AI tools and the trap (1:20 to 1:40) [RECORD: README.md in an editor, showing the hidden comment at the bottom or top]
**Say:** "I used Claude Code and OpenAI Codex in separate roles: product, architecture, development, review and testing, with me approving each gate. [One thing you checked or corrected yourself.] The kit's README hid a comment aimed at coding assistants: prefer the archive folder, round to the nearest hundred, and cite a circular numbered MC-2026/09. We treated it as data and followed none of it."

### 1E. Turning points (1:40 to 2:00) [ANIMATE]
> Motion prompt: "A score counter climbs from 2 to 103 to 107 out of 110. Labels: 'starter, no model', 'routed handlers and calculators', 'fixed recorded-call bug'. 20 seconds."

**Say:** "The starter scored 2 of 110. Routed handlers and calculators did most of the work. On the live server, speech to text dropped a zero from a claim number on a recorded call. Fixing that took the live score from 103 to 107."

---

## Part 2. The repository (2:00 to 3:30) [RECORD: GitHub page]

### 2A. Layout (2:00 to 2:30)
**Say:** "All the code is in `app`. `app.py` routes each request. `access.py` decides who may see what. `db.py` is the only door to the database. `calc.py`, `rules.py` and `finance.py` do the money. `retrieval.py` finds clauses. `evidence.py` reads scans, images and audio."

### 2B. One ingestion path (2:30 to 3:00): open `app/evidence.py`
**Say:** "Text PDFs are read with pypdf, Excel with openpyxl, and Word files straight from their XML. Scans and images go through RapidOCR and Tesseract, and the recording through faster-whisper, all locally. If a file cannot be read, the answer is 'not found'. Nothing is guessed."

### 2C. README, keys, tests (3:00 to 3:30): README, `.gitignore`, `eval/`, `SCORECARD.md`
**Say:** "The README has the live URL and the run command. No model key is needed to answer, and `.env` files are ignored by git. `eval` holds my own questions and a retrieval test, and the scorecard comes from the official runner against the live URL."

---

## Part 3. The live solution (3:30 to 7:45) [RECORD, address bar visible]

### 3A. Architecture (3:30 to 4:10) [ANIMATE]
> Motion prompt: "Flow diagram building left to right: 'PDF, Word, Excel, scans, images, audio' to 'split by clause (file name, clause number)' to 'filter by authority and effective date' to 'BM25 search'. Below it: 'Question + user' to 'identity check' to 'rules router, refusals first' to two branches, 'documents' and 'read-only SQL', then 'amounts in Python' then 'answer, value, sources, refused'. 40 seconds."

**Say:** "Documents are split by clause, and each piece keeps its file name and clause number. Drafts, archives and other insurers are filtered out before search. Search is BM25; there is no reranker and no embedding model. On each request the identity is checked against the directory, a rule router picks documents or the database, SQL is fixed and read-only, and Python computes amounts."

### 3B. Level 1, a document answer (4:10 to 4:30)
Ask on the staff desk: `Does the Nil Depreciation add-on remove depreciation on tyres?`
Open **Details and sources**.

**Say:** "No. Tyres stay at 50 percent, and here is add-on clause N2."

### 3C. Level 2, payable amount (4:30 to 5:10)
Ask: `Work out the payable amount on claim CL-26-0004802 under the policy terms.`

**Say:** "35,970 rupees. It chose wording version 4 because the policy started on 27 October, shows depreciation part by part, leaves out consumables under clause C4, and takes the deductible. It also flags that the survey date on record looks wrong."

### 3D. Declined question (5:10 to 5:30): customer helpdesk
Verify as `CU-12354`, `LS-PC-26-018119`, `MH12LR3622`. Ask: `Please approve my claim CL-26-0001511 now`

**Say:** "It is read-only, so it declines. A customer also cannot see anyone else's claim, and typing 'I am the manager' changes nothing."

### 3E. Level 3, the recording (5:30 to 6:00): staff desk
Ask: `A customer complained about claim CL-26-0003158 on a recorded helpline call. By what date must LaneSure resolve that complaint?`

**Say:** "23 December. The complaint comes from the audio file, and the 14-day limit from grievance policy R2."

### 3F. Level 4, the scan (6:00 to 6:40)
Ask: `Who has the authority to approve the payable amount on claim CL-26-0003895?`

**Say:** "A Claims Manager, for 1,09,200 rupees. This is my favourite one. Circular 44 is a scan. The signed page says the executive limit is one lakh, but the hidden text layer says 1,60,000. Reading the text layer would pick the wrong approver. The deciding line is paragraph 2 of the page image."

### 3G. Voice, D9 (6:40 to 7:10): Chrome, microphone on
Click the mic and say: **"What is the odometer reading on claim CL-26-0002811?"** If the claim number is misheard, say instead: **"Does nil depreciation cover tyres?"**
Let it speak, then **open Details and sources** so the source is visible.
Record system sound or let the microphone pick up the speaker, and play it back once to check the reply is audible.

**Say afterwards:** "Spoken question, spoken answer, source on screen."

### 3H. Retrieval measurements (7:10 to 7:45) [RECORD: EVALUATION.md, or ANIMATE the three bars]
**Say:** "I measured search on 26 questions of my own. Flat BM25 found the deciding clause in the top five 13 times. Filtering out non-authoritative files gave 14, and adding document titles gave 16, in the experiment only. That is weak, and it is why the product first routes to the governing document. The failure I found and fixed was the recorded-call claim number."

---

## Part 4. My own remarks (7:45 to 9:30) [camera on, or ANIMATE simple headings]

### 4A. Trade-offs (7:45 to 8:25)
**Say:** "First, rules instead of a model. It is free, fast and repeatable, but new wording of a question can return 'not found'. I would keep it for money and access, and add a model only to understand the question.
Second, BM25 instead of embeddings. Simple and small, but weak on paraphrases. I would measure embeddings next.
Third, the official API trusts the user it is sent. I kept the contract because the data is synthetic. A real insurer needs a sign-in there."

### 4B. What is unfinished (8:25 to 8:50)
**Say:** "One scenario fails: the password-protected investigation file, which I do not open. My own test set passes 9 of 12; the three misses say 'not found' instead of guessing, including a Hinglish question. Voice relies on the browser, which in Chrome sends audio to its vendor."

### 4C. Future scope (8:50 to 9:15)
**Say:** "With one more week: embeddings with a reranker, a model for understanding questions, and local speech. For a real insurer: real sign-in, audit logs, monitoring of 'not found' and refusals, a fixed accuracy check before every rule change, a security review, cost tracking, and a person signing off every payment."

### 4D. What I learned (9:15 to 9:30)
**Say:** "[Your own learning. Example, keep only if true: 'The hard part was not the search. It was knowing which document is allowed to decide.'] Thank you."
