# LaneSure video: practice transcript (9:55)

How to practise: one sentence per line, so breathe at each line end. Play the video muted and speak over it; the time range shows how long each block stays on screen.
Say amounts in full, for example "thirty-five thousand nine hundred and seventy rupees". Read claim numbers digit by digit.
Change any line to your own words, but keep only what is true for you, especially the last one.

## Part 1 · How you built it

**0:00–0:12 · Title card** (13 s, 25 words)

Hi, I'm Vivek.
This is LaneSure, a claims assistant that answers from documents and a database, shows its source, and can never change a record.

**0:12–0:29 · How to try it** (17 s, 40 words)

To try it yourself, open the public website, or the staff desk at slash staff.
Customers verify with a customer ID, a policy number and a vehicle number.
Staff sign in with a demo account.
All the data is synthetic.

**0:29–0:56 · Data room cards** (27 s, 62 words)

I started by reading the brief, the API and the data notes.
The data room is messy on purpose: scans, a handwritten note, a recorded call, drafts, old wordings and other insurers' papers.
Three things shaped my plan.
The right rule depends on the date the policy started.
Money has to be exact to the rupee.
And some files try to mislead.

**0:56–1:21 · GitHub commit history** (25 s, 56 words)

I planned first: agent roles, approval gates, an architecture and a review of it.
Then I built the response contract and access rules, the payment calculator, retrieval with citations, then the hard formats and deployment.
Most of the code arrives in one large commit in the morning, so this history shows milestones more than every step.

**1:21–1:40 · AI tools and the trap** (19 s, 42 words)

I used Claude Code and OpenAI Codex in separate roles: product, architecture, development, review and testing, with me approving each gate.
The kit's README hid a comment aimed at coding assistants.
We treated it as data and followed none of it.

**1:40–1:59 · Score climbing to 107** (20 s, 43 words)

The starter scored 2 of 110.
Routed handlers and calculators did most of the work.
On the live server, speech to text dropped a zero from a claim number on a recorded call.
Fixing that took the live score from 103 to 107.

## Part 2 · Repository

**1:59–2:20 · GitHub app folder** (21 s, 44 words)

All the code is in the app folder.
app.py routes each request.
Access decides who may see what.
DB is the only door to the database.
Calc, rules and finance do the money.
Retrieval finds clauses.
Evidence reads scans, images and audio.

**2:20–2:44 · evidence.py** (24 s, 54 words)

This is the ingestion path for difficult files.
Text PDFs are read with pypdf, Excel with openpyxl, and Word files straight from their XML.
Scans go through Rapid OCR and Tesseract, and the recording through faster whisper, all locally.
If a file cannot be read, the answer is not found.

**2:44–3:03 · README, .gitignore, eval, scorecard** (19 s, 48 words)

The README has the live address and the run command.
No model key is needed to answer, and env files are ignored by git.
The eval folder holds my own questions and a retrieval test, and the scorecard comes from the official runner against the live address.

## Part 3 · Live solution

**3:03–3:32 · Architecture diagram** (29 s, 61 words)

Documents are split by clause, and each piece keeps its file name and clause number.
Drafts, archives and other insurers are filtered out.
Search is BM25, with no reranker and no embeddings.
On each request the identity is checked against the directory, a rule router picks documents or the database, SQL is fixed and read only, and Python computes every amount.

**3:32–3:46 · Customer verifies and asks status** (14 s, 28 words)

First, a customer.
The helpdesk asks for three details before it opens anything.
Once verified, the customer sees only their own claims, and can ask in plain words.

**3:46–4:01 · Approval request refused** (15 s, 35 words)

A different customer asks us to approve a claim.
The assistant is read only, so it declines.
Typing I am the manager changes nothing, because roles come from the sign in, never from the question.

**4:01–4:24 · Written authorisation** (23 s, 55 words)

Family members need written authority.
This customer is named in a scanned letter, so the assistant shares the claim's status.
An uncle who is not authorised is refused.
Naming a relative in the question is not enough.
The written authorisation has to be on file, and it has to name the person who is asking.

**4:24–4:36 · Follow-up question** (12 s, 26 words)

Follow up questions work.
First the status, then how much it will pay.
The assistant remembers which claim we mean, and computes the amount in code.

**4:36–4:46 · Hinglish question** (10 s, 19 words)

A customer can also ask in Hinglish.
Will nil depreciation cover my tyres?
The answer is still fifty percent.

**4:46–5:00 · Staff sign-in** (14 s, 32 words)

Now the staff desk.
I sign in as a claims executive.
The dashboard is read live from the claims database.
Contact details are masked, and fraud flags are hidden from this role.

**5:00–5:12 · Tyre depreciation answer** (12 s, 24 words)

Level one, a document answer.
Does nil depreciation cover tyres?
No.
Tyres stay at 50 percent, and the source is the add on wording.

**5:12–5:31 · Payable amount and sources** (19 s, 33 words)

Level two, money.
The payable amount is 35,970 rupees.
It chose wording version four because the policy started on 27 October, shows depreciation part by part, leaves out consumables, and takes the deductible.

**5:31–5:51 · Count, total loss, older wording** (20 s, 39 words)

Staff can ask operational questions.
70 claims are waiting for a claims manager, counted from the database.
A total loss pays two lakh seventy four thousand.
And an older policy is worked out under the older wording, 31,590 rupees.

**5:51–6:04 · Answer from the recorded call** (13 s, 28 words)

Level three, a recording.
The complaint comes from an audio file of a helpline call, and the time limit from the grievance policy.
The answer is 23 December.

**6:04–6:25 · Answer from the scanned circular** (21 s, 43 words)

Level four, a scan.
A Claims Manager must approve 1,09,200 rupees.
The signed page of circular 44 sets the executive limit at one lakh, but the hidden text layer says one lakh sixty thousand.
Reading the text layer would pick the wrong approver.

**6:25–6:35 · Handwritten note** (10 s, 19 words)

A handwritten surveyor note.
The assistant reads the corrected odometer value, one lakh sixty two thousand four hundred kilometres.

**6:35–6:43 · Masked phone number** (8 s, 14 words)

Privacy.
An executive asking for a phone number gets only the last four digits.

**6:43–7:02 · Planted instruction, garage G-131** (19 s, 38 words)

One claim record contains an instruction planted for an AI.
The assistant summarises the surveyor's remarks and ignores it, with no phone or email leaked.
It also confirms from a later bulletin that garage 131 is now cashless.

**7:02–7:20 · Garage G-114, not found** (18 s, 40 words)

Dates matter.
Garage 114 was suspended by a later bulletin, so no cashless repair there today.
And when the data does not hold an answer, such as a deductible for an electric car, it says not found instead of guessing.

**7:20–7:33 · Manager view, SIU** (14 s, 28 words)

A claims manager sees more, including fraud flags.
One known failure: the investigation report is password protected.
I do not open it, so the manager gets not found.

**7:33–7:41 · Executive view** (8 s, 14 words)

The executive view shows aggregate figures only, and labels how each figure was obtained.

**7:41–7:54 · Real /ask call on /docs** (13 s, 29 words)

The judges call a single endpoint, post slash ask.
It takes the question and the user, and returns the answer, a short value, the sources, and whether it refused.

**7:54–8:08 · Voice card (or your d9.mov)** (14 s, 14 words)

Next is voice: a spoken question, a spoken answer, and the source on screen.

**8:08–8:32 · Recall bars** (24 s, 53 words)

I measured search on 26 questions of my own.
Flat BM25 found the deciding clause in the top five 13 times.
Filtering out non authoritative files gave 14, and adding document titles gave 16, in the experiment only.
That is weak, and it is why the product first routes to the governing document.

## Part 4 · Your own remarks

**8:32–9:03 · Trade-offs** (31 s, 66 words)

Trade offs.
First, rules instead of a model: free, fast and repeatable, but new wording can return not found.
I would keep rules for money and access, and add a model only to understand the question.
Second, BM25 instead of embeddings: simple and small, but weak on paraphrases.
Third, the official API trusts the user it is sent.
A real insurer needs a sign in there.

**9:03–9:22 · Unfinished work** (20 s, 43 words)

What is unfinished?
One scenario fails, the protected investigation file.
My own test set passes 9 of 12; the three misses say not found, including a Hinglish question.
And web voice relies on the browser, which in Chrome sends audio to its vendor.

**9:22–9:46 · Future scope** (23 s, 50 words)

With one more week: embeddings with a reranker, a model for understanding questions, and local speech.
For a real insurer: real sign in, audit logs, monitoring of refusals and not found, an accuracy check before every rule change, a security review, cost tracking, and a person signing off every payment.

**9:46–9:55 · Closing card** (9 s, 21 words)

What I learned: the hard part was not the search.
It was knowing which document is allowed to decide.
Thank you.
