# Claims desk decision log

19 December 2026 · Implementation snapshot for committee review

The owner approved the architecture at G3 (APR-002), accepted the CR-001 corrections under APR-005, extended consumables under APR-006 and authorised parallel implementation under APR-007. These decisions concern scope and design. Independent review, evaluation and human acceptance remain separate. Deployment and publication require explicit approval. See `coordination/APPROVALS.md` and `EVALUATION.md` for their respective records.

## 1. Route by the decision the caller needs

The desk must distinguish a question about who can approve a payment from an instruction to approve it. A free-form agent would have to infer that boundary on every request. Instead, `app/app.py` validates the caller and dispatches in order to complex documents, finance, lookups, dated events, clause retrieval and finally the payable handler. Handlers return an answer, value, sources and refusal flag. Missing evidence yields `not_found` and clarification uses a null value.

Order matters. A broad match can intercept a more specific request. Test mixed intents and unseen paraphrases, especially where an informational question resembles an action. Some parser and import failures also produce a missing answer, so an evaluation miss warrants checking dependency health.

## 2. Keep authority separate from the question

`app/access.py` resolves the supplied identity and role against the directory. `app/db.py` opens SQLite in read-only mode and uses fixed, parameterised queries. This limits query flexibility but keeps free text out of SQL. Customers normally see their own records. A separate handler checks narrow written delegation for status. Executives receive masked contact details and no fraud flag. Managers have broader access. Surveyor and Head of Claims can be mentioned as business actors without granting API roles.

Directory matching cannot prove who submitted an ID. A real deployment needs authenticated identity. Explicit document handlers also require review whenever a new source is introduced. There is no universal file and section permission table. Protected SIU evidence remains unavailable even to a manager. Other roles are refused (`app/complex_docs.py`, `app/evidence.py`).

## 3. Calculate the amount from the underlying records

`app/calc.py`, `app/rules.py` and `app/finance.py` combine policy dates, repair items, applicable wording and workbook rates under `DATA_DIR`. Python applies completed vehicle age, material depreciation, deductibles and rupee rounding. The gross repair estimate includes consumables for the total-loss test. In a repair calculation the CON add-on determines whether consumables enter the payable amount. Labour remains separate from depreciated parts.

This makes a changed part price or rate testable independently of question phrasing. It also couples extraction to workbook headers and clause formats. The payable calculator explicitly rejects v5 starts from 15 December 2026. Reading a v5 clause does not establish support for a v5 payment.

## 4. Retrieve within the governing document

`app/retrieval.py` selects named sources, parses clauses and uses BM25 with topic aliases for selected questions. Several routes require an expected clause in the top five before extracting a fact. This narrows the risk of quoting a similar draft or another insurer's rule. It also means a new clause number, unfamiliar synonym or changed layout can defeat the handler.

The approved design discussed embedding search and rank fusion. The submitted entry used lexical retrieval and targeted parsing with no general semantic fallback. TASK-RET-V2 added hybrid search (BM25 plus a local dense model, rank fusion) and a quoted-clause fallback; see EVALUATION.md, "Retrieval v2". Measure recall at 1 and 5 separately from answer correctness on paraphrases and changed documents before deciding whether an embedding model justifies its memory and startup cost.

## 5. Explain conflicts that change the answer

A circular can replace an operational SOP limit while the policy wording still says something different. For applicable collision surveys from 14 December, Circular 2026/43 permits photographs up to ₹60,000. The response also states the ₹50,000 figure in F3. `app/events.py` handles collision photo questions. This ruling does not extend the collision threshold to flood claims.

For applicable West-3 flood approvals, Circular 2026/44 shows an executive limit of ₹1,00,000 on the signed image. Its hidden text says ₹1,60,000. The difference would change the approver for ₹1,09,200 to an executive incorrectly. The image requires a Claims Manager. `app/finance.py` checks region and dates before using the extracted thresholds. These figures explain the decision and come from the kit. See `architecture/CHANGE_REQUEST.md` and `architecture/RULINGS.md`.

## 6. Process scans and speech locally

`app/evidence.py` uses RapidOCR and Tesseract for images and CPU int8 faster-whisper tiny.en for English WAV audio. For PDFs with qualifying embedded images the extractor prefers OCR and flags text-layer differences. A process-local cache holds up to 64 entries keyed by format and content hash. Replacing a file changes the key. A restart loses the cache.

Local processing avoids sending documents to a hosted model. A large illustration can be mistaken for a scan, OCR can misread digits and English transcription can miss names or mixed-language speech. The extractor rejects encrypted PDFs, PDFs over 64 pages and WAV recordings over five minutes. The 60-second audio subprocess limit leaves no overhead within the API deadline.

The PM reported a PyAV 19.1.0 incompatibility with the decoder's `metadata_errors` argument and verified 15.1.0 locally. `app/requirements.txt` pins that version alongside faster-whisper 1.2.1. Retest a real WAV in the target Linux image before upgrading either dependency.

## 7. Keep the serving path local and bound conversation state

The current `/ask` path makes no hosted generation call. Gemini free tier followed by OpenRouter free models remains a contingency in the design. A local path avoids API quotas but puts more weight on intent coverage and evidence parsing.

Follow-ups use process memory keyed by data directory, caller ID, role and a supplied conversation ID. This reduces accidental context sharing. Restarts and requests reaching another instance can lose the previous claim. Ask for clarification when context is missing. The Dockerfile prepares an offline speech cache and serves the static desk with the API. Image compatibility, latency and peak memory still require measurement under `architecture/DEPLOYMENT.md`.

## 8. One hosted mode for the official contract and the web pages

`DESK_MODE=public` (set in the Dockerfile) listens on all interfaces and serves only `POST /ask`, `/health`, `/docs` and the LaneSure pages. `/ask` accepts the official `{question, user}` body and therefore trusts the role it is sent; the owner accepted this at the deployment gate because all data is synthetic. The web pages never send a role: the server takes it from a signed session and reads it again from the directory. Demo staff accounts share one password chosen at deploy time. Alternative rejected: putting the sign-in in front of `/ask`, which would break the official scorer.

The web pages record speech in the browser and transcribe it on this server with faster-whisper tiny.en, so audio does not go to a speech vendor. Answers are read aloud only with voices installed on the device. Speaches was considered and not added: it wraps the same engine in a second service.

## Customer sign-in: car number and mobile number

The website asks a customer for the car registration number and the mobile number, and shows the Customer ID and claim IDs only when both belong to the same customer. The product owner chose this for simplicity. It departs from Claims Desk SOP section 2, which confirms the policy number and registration number, and it is weaker than a one-time code: whoever knows both details can sign in. Five wrong tries from one address lock sign-in for 15 minutes. A one-time code is a later idea.
