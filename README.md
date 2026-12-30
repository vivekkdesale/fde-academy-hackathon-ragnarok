# LaneSure claims desk

**Built at FDE Academy Hackathon RAGnarök** · FDE Academy Founding Summit, Goa · 18 to 19 December 2026 · Hiring partner: Algoleap

A read-only claims assistant for a motor insurer: customers and claims staff ask about cover, claim status, payable amounts and approval authority, and every answer names the file and clause or the database tables behind it.

| | |
|---|---|
| Live assistant | Website: https://fde-academy-hackathon-ragnarok-157672971435.asia-south1.run.app · staff desk: https://fde-academy-hackathon-ragnarok-157672971435.asia-south1.run.app/staff · API: `https://fde-academy-hackathon-ragnarok-157672971435.asia-south1.run.app/ask` · [try the API](https://fde-academy-hackathon-ragnarok-157672971435.asia-south1.run.app/docs) |
| Short address | http://lanesure.work.gd redirects to the website. Some networks, including Airtel, block `work.gd`; use the address above |
| Video walkthrough | [Watch or download](video/LaneSure_video_en-IN-PrabhatNeural.mp4) (9:55, synthetic narration) · [transcript](video/TRANSCRIPT.md) |
| Team | GitHub [vivekkdesale](https://github.com/vivekkdesale) |

## What it does

- **Works out the money in code, and shows the working.** "Work out the payable amount on claim CL-26-0004802 under the policy terms." gives ₹35,970 with each part, depreciation rate, deductible and clause.
- **Reads what is on the page, not the hidden text.** "Who has the authority to approve the payable amount on claim CL-26-0003895?" gives Claims Manager for ₹1,09,200: Circular 2026/44 shows ₹1,00,000 on the signed page, while its hidden text layer says ₹1,60,000.
- **Holds the access rules.** "What is the phone number of the policyholder on claim CL-26-0004577?" gives a claims executive only the last four digits; a customer asking about someone else's claim is refused.

There is also a LaneSure website with a claim helpdesk, a staff desk (`/staff`) with the open-claim queue, and an executive view of aggregate figures. To try the helpdesk, verify with car registration `TS09HY6441` and mobile number `01048 97481` (made-up data from the kit). Staff and executive logins are shown in the video; their password is not published.

## Who it is for

| User | What they get |
|---|---|
| **CXO, the key decision maker** | Executive view: claim volumes, turnaround, disputes, payment exceptions, source coverage and cost, each with how it was obtained. Aggregates only, no personal data |
| Claims Manager | All claims, referrals, approval limits and fraud flags |
| Claims Executive | Amount, rule and source for any claim, with contacts masked |
| Customer | Status and payable amount for their own claims |

## How it works

```mermaid
flowchart LR
    U([Customer / Executive / Manager]) --> A["POST /ask<br/>FastAPI"]
    W([LaneSure web pages]) -->|signed cookie session| A
    X([CXO: key decision maker]) -->|executive view| W
    W -->|aggregates only| B
    A --> C["Identity check<br/>staff and customers tables"]
    C --> R["Rules router<br/>read-only, refusals first"]
    R --> H["Typed handlers<br/>documents, finance, lookups,<br/>dated events, clauses"]
    H --> D[("Documents<br/>PDF, Word, Excel, scans,<br/>images, audio")]
    H --> B[("SQLite, mode=ro<br/>parameterised SELECTs")]
    H --> P["Amounts in Python"]
    P --> O["answer, value, sources, refused"]
    H --> O
```

No hosted model is called to answer: routing is rule based, clauses are found with BM25, scans and images are read locally with RapidOCR and Tesseract, and the recording with faster-whisper `tiny.en`.

## Voice

The Lane agent sends nothing to a speech vendor, and needs no key or paid service.

| Part | Module |
|---|---|
| Speak to Lane (mic button) | Recorded in the browser (up to 15 seconds), turned into text on this app's own server by `faster-whisper` `tiny.en`. English only; the audio is not saved. You check the text, then send it |
| Lane reads answers aloud | The browser's `speechSynthesis`, using only voices installed on the device. With none installed, it stays silent |
| Recorded helpline call in the data | `faster-whisper` `tiny.en`, run on the server's CPU |
| Local desk page only (demo mode) | `faster-whisper` `tiny.en` dictation, in `app/dictation.py` |

## Run it on your laptop

Needs Python 3.12 and, for scans, Tesseract.

```bash
python3.12 -m venv .venv && . .venv/bin/activate
pip install -r app/requirements.txt
export HF_HOME=$PWD/.venv/hf
python -c "from faster_whisper.utils import download_model; download_model('tiny.en')"
HF_HUB_OFFLINE=1 DESK_MODE=scorer python app/app.py     # serves http://127.0.0.1:8000/ask
```

Or with Docker: `docker build -t lanesure . && docker run -p 8080:8080 -e PORT=8080 lanesure` (the image runs in hosted mode).

Deploy to Cloud Run from Cloud Shell: `bash deploy.sh`. It asks for a demo password and creates the session secret there; no key or password is stored in this repository.

## Results

| Test | Result |
|---|---|
| RAGnarök scenarios against the live URL, from [SCORECARD.md](SCORECARD.md) | 107 of 110 checked, plus voice |
| Our own end-to-end questions in `eval/` | 9 of 12 |
| Automated tests | 176 passed |

Details in [EVALUATION.md](EVALUATION.md), the product brief in [PRD.md](PRD.md) and the key decisions in [DECISIONS.md](DECISIONS.md).

## Known limits

- The protected SIU file is not opened, so scenario E7 is not answered for a claims manager.
- Some rewordings and Hinglish questions return `not_found` rather than an answer.
- On the public URL `/ask` trusts the `user` it is sent, as the official API contract does. All data is synthetic. A real deployment needs a sign-in system.
- Voice is English only and the small model can mishear claim numbers, so the text is shown for checking before it is sent.

## Built with

Python, FastAPI, rank-bm25, pypdf, openpyxl, RapidOCR, Tesseract, faster-whisper; Docker and Google Cloud Run. Built with Claude Code and OpenAI Codex working as separate roles (product, architecture, data, development, review, testing) with a human approving each gate; see `coordination/`.

---

*LaneSure General Insurance is a fictional company. Every name, number and record in this repository is synthetic.*
