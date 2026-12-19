# Feasibility and business capability assessment

## Decision context

This is a feasibility assessment for the synthetic RAGnarok demonstration, not a production approval or a validated business case. The committee requirements are recorded in `coordination/REQUIREMENTS_MATRIX.md`. The business hypothesis and ROI sensitivities are in `gtm/COMMERCIAL_OPPORTUNITY.md`. The actual application and its limits are described below. Deployment remains gated by G7 and explicit human approval.

The implementation can demonstrate cited claim answers, rule lookups, deterministic calculations and access controls over the supplied synthetic kit. It has not established that live insurers have these problems at the same frequency, that users will adopt it, or that it saves money. The committee has accepted business discovery conditionally and ROI arithmetic while retaining assumptions and outstanding interviews (APR-005).

## Capabilities, architecture and committee fit

| Business capability | Architecture in current implementation | Committee requirements and evidence | Feasibility and limit |
|---|---|---|---|
| Answer from supplied policy, claims and operational evidence | FastAPI request routes through role validation and typed handlers for finance, complex files, lookups, dated events and clause retrieval. Responses contain answer, value, sources and refusal state. | RQ1, RQ7, RQ9. Scenario map in `evaluations/SCENARIO_MATRIX.md`. | Demonstrable against kit. Scenario mapping is not proof of passing. |
| Calculate payable and authority values | Python calculator uses policy dates, claim items and workbook rates. Finance parses relevant circulars, including the image-first E1 rule. | RQ6, B4-B7, D5, D7, E1. | Deterministic for supported formats and cases. v5 payments remain unsupported. |
| Protect records and refuse out-of-role requests | Directory-backed user and role check, fixed SQL, customer ownership check, executive masking, manager access, refusals and restricted SIU handling. | RQ2, RQ3, RQ8, RQ29; C2-C6, E3, E4, E7. | This validates directory consistency, not caller identity. Browser role and ID are user-entered. Production requires authenticated identity and server-side role claims. |
| Retrieve rules and cite the basis | Clause parsing and BM25 lexical retrieval with aliases and handler-specific checks. | RQ7, RQ10, RQ17; mapped scenario citations. | No general semantic vector search in current code. Recall measurements and before/after retrieval comparison remain required. |
| Read difficult local evidence | RapidOCR, Tesseract and CPU int8 faster-whisper for selected image and audio paths; image text is checked against scanned PDF text layers. | RQ11, RQ12; E1, E5, E7, E8. | Local processing avoids hosted transfer. OCR, English-only audio, protected credentials and damaged evidence remain constraints. |
| Serve a usable desk | FastAPI serves `app/static`; browser supports text, optional speech recognition and local speech playback. | RQ1, RQ22, frontend acceptance. | Browser speech recognition can use a browser service when on-device processing is unavailable. UI warns and asks before that path. A headed browser check is required. |
| Control tower, audit views and operational monitoring | Not part of current implementation. | RQ25 is future scope. | Requires separate product, data and governance design. Do not imply it is available. |

All 45 scenarios are mapped to 114 points, but mapping is distinct from implementation, tests and acceptance. The current full official run and scenario-level results must be taken from the latest PM/QA evidence. E7, damaged audit, any remaining scorer failures and human acceptance remain open where not explicitly closed in that evidence.

## Build, buy or partner

| Path | Fit | Cost and control | Decision |
|---|---|---|---|
| Build the thin question and answer layer | Fits the kit’s exact rules, citations and scenario scoring. | Highest internal responsibility for parsers, evaluations, access control and upkeep. Actual engineering cost is unmeasured. | Appropriate for the hackathon demonstration and a controlled pilot prototype. |
| Buy an enterprise claims or assistant product | Could provide support, identity integration, audit and service commitments. | Prices, capabilities, data terms and fit are unknown. Vendor claims in industry research are not independently validated. | Run a hands-on comparison and procurement review before selecting. |
| Partner with claims core, document or speech vendors | May reduce integration burden and improve supported formats. | Contract, data processing, service dependency and ownership require diligence. | Consider after requirements and data boundaries are agreed. |

No vendor selection or build-versus-buy business case is established. The existing commercial model is a scenario analysis with assumed volumes, rates, adoption, leakage and costs. The base case has negative three-year net value under its assumptions. Do not use it as a forecast or purchase justification.

## Cloud and on-premises deployment

**Hackathon option:** containerised Cloud Run is preferred by the participant kit. It offers a quick demonstration path and managed HTTPS. Free eligibility, account credits, cold start, regional capacity, peak memory and operating cost have not been measured. The prepared image requires an anonymous public model download during build and includes synthetic kit data except the credential-bearing IT export. Preserve SIU protected status and exclude secrets. G7 approval and a reviewed upload manifest are prerequisites.

**Production cloud:** a private project with authenticated users, managed secrets, restricted network access, encryption, central logs and explicit region selection is a candidate. Data residency, retention, subprocessors, model terms, security controls and regulator obligations require Security, Compliance, Legal and privacy review. No production cloud has been selected.

**On premises or private cloud:** may keep documents and inference inside insurer boundaries, useful where external transfer is disallowed. It shifts GPU/CPU capacity, model updates, patching, monitoring, backups, disaster recovery and support to the insurer or partner. No hardware or operations estimate exists.

Choose only after the CIO and Information Security approve a data-flow diagram, threat model, identity model, data retention schedule and total-cost comparison. Keep the hackathon public URL, if separately approved, limited to synthetic data and an explicit demo warning.

## Security, governance and compliance

The product rules require read-only data, allow-listed parameterised queries, role checks against directory data, masking, citations, refusal for actions and treatment of document instructions as untrusted content. The application follows those design choices in its current handlers. A caller-entered identity remains forgeable, so this does not constitute production authentication or an access assurance.

Governance needed before a real pilot includes named business owner, approved rule-source register, document version and integrity process, human review for payment decisions, audit retention, incident response, access recertification, DPIA/privacy review and a process for correcting wrong answers. The assistant never approves or settles a claim.

Industry research records the 5 September 2024 IRDAI Master Circular and flags that later amendments have not been checked. Compliance must verify the current requirements, applicability, retention, customer notices and outsourcing terms before production. No legal or regulatory approval is inferred.

The kit SIU password is in a sensitive export and E7 remains subject to explicit access permission. Exclude that export from the build context. Do not decrypt or distribute protected contents without authorised access. Use an explicitly approved secret-injection mechanism if a permitted runtime workflow is later designed.

## Budget, service levels and operational monitoring

The SaaS-style figures in `gtm/COMMERCIAL_OPPORTUNITY.md` are assumptions, not supplier quotes. They include illustrative implementation, subscription, support and infrastructure values, while vendor costs and margins are unknown. The base case is negative over three years. Budget approval should wait for measured pilot inputs and quotes. No spend is authorised here.

For a pilot, agree a capped budget, claims volume, user cohort, allowed data, named approvers, duration and stop conditions. Track exact-to-rupee calculation rate, correct in-force clause rate, lookup time, adoption, human corrections, refusal/access incidents and availability. Establish a baseline with matched manual cases. Have claims staff review every amount. Do not claim avoided leakage without independently validated counterfactuals.

The API requirement is 60 seconds. The current audio subprocess timeout can consume all 60 seconds before request overhead. Cloud Run starting settings of one instance, one worker, concurrency one, two CPUs and 2 GiB are proposals only. Peak RSS, cold/warm latency, throughput, failure rate and recovery objectives remain unmeasured. Define production SLOs and alert thresholds with the insurer before any service commitment.

Operationally, assign owners for source updates, rate-table checks, dependency patching, key rotation, backups, incident response and evaluation after every rules or model change. Add central metrics without claim text or personal data in logs. Verify database immutability, access denials, masking, provider use, latency, OCR/audio errors and stale source detection. Provide a human fallback and rollback plan.

## Adoption and delivery sequence

1. Complete independent review, scenario evaluation, headed browser checks and human acceptance for the demonstration. Resolve the remaining failures and open requirements from the current closure register.
2. For any pilot, recruit a claims sponsor and a small executive cohort. Train users on citations, missing evidence, escalation and the rule that a person remains responsible for decisions.
3. Run in shadow mode beside the existing process. Compare outputs without changing claim outcomes. Record corrected answers and time spent.
4. Security, Compliance, Legal, IT and Procurement review identity, source rights, data flows, retention, vendor terms and support before live claim data.
5. Approve budget only after measured error, time and adoption results support a quantified case. Expand gradually with monitoring and a documented stop path.

## Readiness summary

**Feasible for:** a local synthetic-data demonstration of supported, cited desk questions and deterministic calculations.

**Not established:** production identity, regulated-data handling, full scenario pass, measured retrieval quality, complete difficult-file coverage, sub-60-second audio responses, availability, production costs, ROI, commercial demand or compliance approval.

**Recommendation to PM:** describe this as a promising prototype with conditional business discovery. Preserve the human approval boundary. Close evidence and acceptance gaps before presenting it as ready for a pilot. Any pilot should begin in shadow mode with synthetic or explicitly approved data and a budget cap.
