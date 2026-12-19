# Deployment architecture and G7 readiness

## Current state and gates

APR-007 authorises implementation and preparation work. It explicitly leaves deployment, public pushes, external expenditure and submission to the human. There is no G7 authorization recorded. This document describes readiness work and dependencies. No build, deployment or live-service result is claimed.

Committee requirement RQ15 calls for a live service, and RQ30 requires cloud account and G7 approval. RQ1 requires the API response within 60 seconds. The participant kit prefers Cloud Run. The current application serves `app/static` at the root, static assets under `/static`, and `POST /ask`. The local user-entered identity and role are suitable only for the fictional synthetic-data demo. They do not authenticate a real caller.

## Deployment choices

| Option | Benefits | Limitations and approval dependencies |
|---|---|---|
| Cloud Run, private | Fast container deployment, managed TLS and scaling. Matches the kit preference. | Account, region, budget, IAM, data flows, residency, retention, security review, image and latency are unverified. Needs G7. |
| Insurer private cloud or on-premises | Can keep records and processing within insurer-controlled infrastructure. | Capacity, HA, patching, backups, observability, model distribution and support transfer to the insurer or partner. No hardware or operations estimate exists. |
| Managed vendor service | May supply support, identity integration and contractual service levels. | No product comparison, supplier quote, DPA, security evidence or residency review exists. Procurement and vendor risk approval required. |

Select the target only after CIO, Information Security, Compliance, Legal and Procurement review a threat model, data-flow diagram, identity model, source rights, retention plan and total cost. Keep any hackathon endpoint private unless public access is explicitly approved. Do not connect real claim data to the demo.

## Image and data boundary

Use a Linux amd64 image with Python 3.12. The Dockerfile runs the FastAPI app as a non-root user on the host-provided PORT and includes the static frontend. It carries the synthetic kit database and documents needed for demonstration. Upload filters exclude the IT service desk export because it contains credential material. Validate the effective Docker and cloud upload manifests immediately before any authorized build. Check hidden files, symlinks, temporary outputs, logs and key-like files. Preserve protected source files without extracting their contents.

The SIU case file is encrypted. E7 access is separately limited to credentials and permissions explicitly authorized for the hackathon. The image must not contain decrypted text, personal credentials or a developer's token cache. If approved access is later used, provision a purpose-specific secret at runtime, prevent it from reaching logs, prompts or image layers, and keep resulting caches outside `data/`. A real deployment requires an owner-approved access and retention policy.

## Runtime and dependency design

The image installs pinned Python libraries, Tesseract and native CPU libraries for OCR/audio. The tiny.en model is downloaded anonymously at build time to the image's Hub cache, then runtime Hub access is disabled. There are no paid inference credentials or default hosted model providers. The application handles current mapped questions with local code. Browser speech recognition may use a browser vendor service if on-device recognition is unavailable. The UI asks before that path and advises general questions only. Review browser behavior and user notices for any real deployment.

Dependency pins reflect the inspected local environment, including PyAV 15.1.0 for faster-whisper metadata compatibility. This does not establish Linux wheel compatibility. A clean Linux image build, offline model load, OCR and English WAV smoke tests remain required. Record the resolved dependency lock and model revision as build evidence.

## Capacity, latency and service commitments

The current proposal of one instance, one worker, concurrency one, two vCPUs and 2 GiB RAM is an initial test profile, not a measured production setting. In-memory follow-up state is lost on restart and is not shared between instances. Evaluate stateless clarification or an approved session store before scaling out.

RapidOCR model files total about 16 MB. The tiny.en model allowance is about 80 MB, not measured in this image. Native libraries, Python, PDF parsing, document indexes, image/audio buffers and concurrent requests add memory. Measure final image size, cold start, peak RSS, concurrency, OOM behavior and CPU load using representative synthetic scans and WAV files. Keep a documented safety margin and cap request bytes, PDF pages, image dimensions and audio duration.

R1 sets a 60-second request limit. `app/evidence.py` allows 30 seconds for image processing and 60 seconds for WAV transcription alone. That audio timeout leaves no time for routing, response serialization or network overhead. Until fixed and measured, audio latency is not compatible with the end-to-end target. Define percentile latency and availability objectives with the business owner. Do not advertise an SLA before measurement and operational ownership.

## Security and governance controls

- Authenticate with insurer-managed identity and derive role server-side. Do not trust a role supplied by an unauthenticated browser.
- Use least-privilege read-only service credentials, fixed parameterised queries, network restrictions, encryption and managed secret storage.
- Enforce owner scope, executive masking, manager authorization, refusal cases and restricted evidence controls before retrieval. Review each new handler and source against these rules.
- Keep claim text and credentials out of telemetry. Record request IDs, latency, handler, refusal reason category, source version and errors without personal details.
- Define retention, deletion, access review, incident response, source approval, change control and human review of every financial decision.
- Obtain privacy, security, compliance and legal review of current regulations, data residency, subprocessors, consent, customer notices and outsourcing terms. Industry research checked the 2024 circular and explicitly did not verify later amendments.

The assistant provides decision support and must never approve, reject, settle or amend a claim.

## Budget, operations and monitoring

No cloud quote, account-credit balance, vendor price, support cost or on-premises estimate has been verified. The commercial model contains assumptions and does not establish a positive base-case three-year return. Obtain quotes and an explicit capped pilot budget before procurement or paid runtime use. APR-007 does not approve spending.

Before release, name an operational owner and on-call path. Monitor availability, p50/p95 latency, timeout rate, memory, CPU, OCR/transcription failure, missing-source rate, refusal rate, access-denial tests, stale documents, dependency vulnerabilities and human corrections. Alert without logging claim content. Maintain a tested backup, recovery and rollback plan. Set service hours and support response targets with the business owner.

The pilot should begin in shadow mode. Compare the assistant with manually checked cases, track minutes per lookup, clause correctness, exact payable correctness, adoption and corrections, and keep all payments under human control. Budget continuation only after Finance, Claims and Risk review the measured outcomes.

## G7 readiness checklist

G7 should be requested only after the following evidence is ready:

1. Human authorization for deployment, target environment, region, public/private access and any spend.
2. Independent review and human acceptance of the application scope, plus official scenario and regression results.
3. Clean Linux build with pinned dependency resolution and offline OCR/audio tests.
4. Reviewed source manifest and secret scan, including proof that the IT export and credentials are excluded.
5. Authenticated identity and server-side roles for any non-synthetic data.
6. Measured cold/warm latency, peak memory, failure recovery and static UI behavior. Audio must fit within the end-to-end 60-second requirement.
7. Security, privacy, compliance, legal and procurement approvals for data flows, access, retention and vendors.
8. Monitoring, incident response, human fallback, rollback and named operational ownership.
9. Post-deployment smoke tests for every role, access denial, masking, source citations, read-only behavior and representative requests.

Until those items are evidenced and G7 is explicitly approved, status remains **NOT DEPLOYED** and no live URL or service commitment should be presented.
