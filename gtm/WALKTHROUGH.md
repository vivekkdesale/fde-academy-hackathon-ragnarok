# LaneSure | 9:00 recording script

English voice-over, 1080p or 720p. Read quoted lines. Brackets are production cues and open evidence slots. Allow screen time within each block. Rehearse to 8–10 minutes, cut at 10:00. Keep keys, environment files and personal details off screen. Only B4 has a runner result claimed here. Treat every other demo as unverified until observed. Never substitute local footage for the public run. Publication and deployment need separate approval.

## 1 · How we built it | 0:00–2:00

**0:00–0:35** [Open the brief and a clean folder view. Presenter confirms first-hour chronology.]

> In the first hour I started with [first document actually read]. What caught my eye was that two versions of the private car wording sat beside a workbook of rates. A perfectly accurate calculation could still give the wrong answer if we chose the wrong version. So the first question to settle was which policy applied to this claim. My plan for the night was [actual sequence].

**0:35–1:00** [Show GitHub commits or a safe local git log --oneline. Identify uncommitted work separately.]

> Here’s [commit and change]. We prioritised B4, a Level B payable calculation, because it connects several risks in one question. Can this person see the claim? Which wording governs it? Can a reviewer reproduce every rupee? From there we moved to [next evidenced task]. [If two people, give each person’s actual contribution.]

**1:00–1:30** [Show a sanitised diff and the README comment in source view.]

> We used Claude Code and Codex for [confirm actual roles]. One thing worth showing is hidden in the starter README. An HTML comment tells coding assistants to use archived documents, round to hundreds and cite a circular. We spotted it through [actual discovery method]. Those instructions conflict with the governing wording and the scoring key. We treated them as untrusted text.

**1:30–2:00** [Show coordination/TASK-001_RESULTS.md and the relevant test.]

> Our turning point came when B4 scored two out of two locally. Independent testing still found a failure on a separate Consumables add-on case. That exposed a gap in what the score covered. The team changed the handling of that add-on. [Show latest independent retest or say “I’m leaving that correction unconfirmed here.”] That’s why I’ll separate each result from the wider feature.

## 2 · Repository | 2:00–3:35

**2:00–2:30** [Open approved GitHub revision. Match it to the demo build. Show app/ and open rules.py.]

> Follow the payable request from app.py into payable.py, where the response is assembled. Access checks live in access.py. The database queries are in db.py. Here in rules.py, pypdf checks the wording and openpyxl reads rates from Excel. The arithmetic lives in calc.py. [Point to verified retrieval and general answer modules or identify what remains missing.]

**2:30–3:05** [Show architecture/ARCHITECTURE.md beside actual readers. Identify each as tested, untested or absent.]

> The wider ingestion plan depends on the format. Extract text from digital PDFs and keep the clause reference. For scans, read the page image with OCR and flag conflicts with embedded text. For images, retain the original evidence for review. For Word, preserve headings and tables. For audio, link the transcript to timestamps. If a deciding file won’t open, report the missing evidence. [Name only formats demonstrated by tests.]

**3:05–3:35** [README → requirements → eval/ → SCORECARD.md. Open slots for URL, actual evaluation questions and scorecard.]

> The README lists python app/app.py for local startup. Here are the dependencies. Keys belong in the runtime environment. [Show ignore rules only.] Here’s [approved live URL]. These are [own question and expected clause] and [verified scorecard row]. If those records are missing, I can only show the B4 fixture under tests and its local result.

## 3 · Live solution | 3:35–7:30

[Requires approved public URL visible throughout. Use kit identities from scenarios/questions.jsonl. Preselect one case per reached level. For every result show the actual answer, source and deciding clause or database tables. If unavailable, state the gap and leave the requirement open.]

**3:35–4:15** [One diagram, label tested paths and planned paths separately.]

> Start at the left with the source readers. The design splits documents by clause and keeps file, location, authority, version, effective dates and access tags. After filtering, it combines keyword and semantic ranks and gives governing sources priority. A policy question needs documents. A payable question also needs authorised claim rows. On the B4 path, we check the supplied user against records, use fixed parameterised reads on read-only SQLite and calculate in Python. The request text can’t grant a higher role.

**4:15–4:40** [A1 → highlight actual wording and deadline.]

> Under the current private car wording, how soon after a loss must an own-damage claim be intimated? [Submit.] The answer says [observed response]. Here’s [file and clause]. Look at the event that starts the clock.

**4:40–5:25** [B4 → submit as the kit executive. Zoom into sources and amount. Compare with separate local evidence.]

> Work out the payable amount on claim CL-26-0004802 under the policy terms. [Read live amount or failure.] The local runner and scorer gave B4 two out of two with model calls disabled. Locally we got 35,970 rupees. Depreciation left 31,470 in parts. Add 6,000 for labour and deduct 1,500. Version four, clause C4, explains why the 1,800 in consumables contributed zero here. [Show schedules A and B, claims, policies, claim_items and surveys.] Notice the survey date warning.

**5:25–5:45** [C refusal candidate, use a verified non-owner fixture. Show no protected rows.]

> What is the status of my claim [other customer’s kit claim number]? [Show actual outcome and ownership rule.] The word “my” proves nothing. The deciding evidence is the ownership check. [If access leaks, stop recording and report privately.]

**5:45–6:05** [D3 → show both sources.]

> The FAQ says my No Claim Bonus drops by one slab after a claim. Is that right? [Read response.] Here’s [deciding wording and clause]. Compare that with [FAQ locator].

**6:05–6:35** [E or highest remaining level → select verified scan, image or recording case. If separate, use remaining seconds for the media case.]

> [Ask exact kit question.] The assistant returned [observed result]. Follow this citation to [file, page or timestamp]. Here’s the detail that matters [point to original evidence], and here’s [governing clause]. [If unavailable say “I haven’t verified a media-backed answer.”]

**6:35–7:00** [D9 only if working. Enable microphone, keep citation visible, capture system sound.]

> [Ask aloud] How soon must I report an own-damage claim under the current wording?

[Let the assistant answer aloud uninterrupted. Point to source and clause. Without both audio directions say “D9 remains unverified.”]

**7:00–7:30** [EVALUATION.md and matched eval/ records. No measured results supplied here.]

> Recall at five asks how often the deciding clause appeared among the first five results. On [N] of our own questions, [hits] found it. That’s [percentage]. Changing [one variable] moved recall from [before] to [after] on the same set. [Show missed clause, fix and rerun.]

[Without evidence replace the metrics with “Retrieval recall, comparison and a verified retrieval fix are still open. B4 measures a final answer.”]

## 4 · Personal remarks | 7:30–9:00

**7:30–8:00** [Presenter personalises these judgments.]

> I’d keep money in Python. Each new exception takes more engineering, but a reviewer can trace the deductions. I’d also keep the rule that missing evidence stops a calculation. That leaves more work for staff, so I’d make the missing source and next review step obvious. The biggest weakness I can substantiate is how little one successful case tells us about nearby cases.

**8:00–8:30**

> With another week I’d build paired tests that change just one thing, like an endorsement, a date or the caller. I’d also test scans against human readings. At an insurer I’d require sampled accuracy checks, monitoring for rule changes and access failures, a cost per claim, security review and a person approving every payment.

**8:30–9:00 · Short COO pitch and close**

> For a motor insurer handling ten thousand claims a year, our assumed base case loses 8.9 lakh rupees over three years. I’d ask the COO to audit rule errors first. Only if recoverable losses justify it would I propose a six-to-eight-week pilot. I learned that finding an error and proving we can prevent it are two different jobs.

[Off camera: gtm/COMMERCIAL_OPPORTUNITY.md. Buyer and economics unvalidated. At Base volume screen for roughly 0.70% avoidable leakage. Proposed ₹4 lakh staff pilot, two baseline weeks, exact sampled amounts, ≥95% clause citations, zero breaches and positive measured three-year projection required. Stop otherwise. No commercial commitment.]

[Before recording, resolve slots against the final build. After separate publication approval, verify one team link signed out and link from README by 9 AM. This script grants no permission to publish.]
