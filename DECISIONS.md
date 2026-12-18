# Decision log

All entries are PROPOSED for G3, not approved. No tests have been run yet, so no reason cites a measurement.

## Decision 1: A rules router and typed handlers, not a free-form agent.
- **Context:** amounts must be exact, access must hold, and free model quotas are small.
- **Options:** model agent with tools; plain RAG; rules router with model fallback.
- **Chosen because:** the owner's earlier plan; it lets database and calculator questions run without a model call.
- **Trade-off:** more code; unseen wording may miss the rules.
- **Revisit when:** reworded variants of the scenarios are routed wrongly.

## Decision 2: All amounts and dates are computed in Python from values read out of the documents and database.
- **Context:** R5, and the judges may change the data folder.
- **Options:** model arithmetic; hard-coded rates; extracted rates plus calculators.
- **Chosen because:** repeatable, testable to Rs 1, and follows changed rates.
- **Trade-off:** extraction needs parsers that can break.
- **Revisit when:** a document layout cannot be parsed reliably.

## Decision 3: SQLite is opened read-only with fixed queries that carry the user's scope.
- **Context:** R2, R3, and planted instructions in free text.
- **Options:** text-to-SQL; fixed parameterised queries; filtering results afterwards.
- **Chosen because:** another customer's row is never fetched and nothing can be written.
- **Trade-off:** a new kind of count needs a new query.
- **Revisit when:** judges' variants need queries the fixed set lacks.

## Decision 4: Metadata filters first, then BM25 and bge-small merged by rank fusion.
- **Context:** stale, proposed, draft and other-insurer texts look like valid rules.
- **Options:** BM25 only; vectors only; filtered hybrid.
- **Chosen because:** the owner's earlier plan; filters remove invalid texts and embeddings help reworded questions (F5).
- **Trade-off:** larger image and memory use.
- **Revisit when:** the host cannot load the model, or BM25 alone scores the same.

## Decision 7: Access is decided in code by a file-by-file table that denies by default.
- **Context:** R2; some customer answers need one internal section (F5 cites Manual 3.4).
- **Options:** let the model judge; folder-level access; explicit table by file and section.
- **Chosen because:** it can be tested, and a new or unlisted file is not exposed.
- **Trade-off:** a new file stays hidden until it is added to the table.
- **Revisit when:** a valid question is refused or a judge's data adds files.

## Decision 5: Gemini free tier first, then OpenRouter free models; no Groq.
- **Context:** free tiers only (R8).
- **Options:** Gemini then OpenRouter; Groq; local model only.
- **Chosen because:** the owner's stated choice; speech-to-text runs locally.
- **Trade-off:** OpenRouter allows 50 requests a day without credit; Gemini's unpaid tier may use prompts (data is fictional).
- **Revisit when:** quota errors appear in the evaluation run.

## Decision 6: Scans, images and audio are read once and cached by file hash.
- **Context:** vision calls use quota and add latency.
- **Options:** read at question time; hand-typed text; hash cache.
- **Chosen because:** repeat runs cost nothing and changed files are still read again.
- **Trade-off:** a changed scan at test time needs a working model or local OCR.
- **Revisit when:** OCR misreads a deciding figure.
