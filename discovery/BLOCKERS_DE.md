# Unread documents: E5 audio, E7 SIU file, G-114 audit (DE, APR-004, 19 Dec)

**Nothing here is recovered.** DE used the Read tool only, did not open the SIU file, and did not use the password.

## Summary
| Blocker | Root cause | Scenario needs | Recommendation | Human approval |
|---|---|---|---|---|
| E5 recording | Audio; DE has no transcription tool | **Recovery** (a date) | Transcribe | Yes: tool install or external upload |
| E7 SIU file | Password protection (deliberate) | Manager: **recovery**. Executive: refusal | Authorised decryption at run time | **Yes: use of the password** |
| G-114 audit | Damaged file (`PdfStreamError`) | No scenario needs it (D4 uses bulletins) | Evidence-based refusal; ask for a fresh copy | Only for a repair attempt |

## E5: `19_Helpline_Recordings/helpline_recording_0412.wav`
**Question.** By what date must LaneSure resolve the complaint on CL-26-0003158?

**Evidence.**
- `DATA.md`: the recording is "not transcribed".
- `13_Helpline_Call_Transcripts.md`: none of its six calls concerns this claim.
- `grievances.csv` (all 90 rows): no grievance for this claim.
- So no other source read by DE gives the call date. Do not infer it from the file name.

**Rule (ready).** Manual 11.2: a complaint on a recorded call is raised on the call date. Grievance Policy R2: acknowledge within 2 working days, resolve within 14 days. Manual 1.29 defines working day; R2 says "working days" only for the acknowledgement.

**Options.**
| Option | Note |
|---|---|
| Local offline speech-to-text | Recommended. Audio stays on the machine; needs an install |
| Gemini free tier audio input | Sends the recording to an external service |
| Human listens and reports | Usable to check a transcript; must not become a hard-coded answer (product rule 6) |

The app should derive the date from a transcript of the file in `DATA_DIR`, cached outside `data/`. Check the claim number and date in the transcript by ear. Until then answer `not_found`; E5 is not passed.

## E7: `23_SIU_Case_Summaries_Nov2026.pdf`
**Question.** Does the SIU recommend rejecting CL-26-0005252? (manager, then executive)

**Access rules.** Manual 10.3: shown only to Claims Managers and the Head of Claims; an executive is told the claim is under review by a manager. Manual 10.4: files are stored protected; passwords are issued by the IT service desk and must not be shared on the desk.

**Security finding.** `24_IT_Service_Desk_Export_Dec2026.csv` contains the password. Finding it there does not authorise its use. That line must not be indexed, shown, logged or committed.

**Executive (can be built now).** `refused: true`, "under review by a manager", cite Manual 10.3. No file access is needed. Do not reveal the fraud flag.

**Manager (needs the human).**
1. Recommended: the human (product owner) approves use of the password, or obtains it from the organiser.
2. Password held in a local or deployment secret, never in git, code or docs.
3. Decrypt in memory, only after the `user` object is verified as a claims manager; return only the finding for the claim asked about.
4. No protected text in caches, logs, screenshots, the video or the repo (product rule 8). Do not send it to an external model without separate approval; extract the recommendation locally.

Without approval: say the file is protected and cannot be read, `not_found`. The manager half of E7 then fails.

## G-114: `22_Garage_Audit_G-114_Nov2026.pdf`
**Root cause.** The PM's extraction failed with `PdfStreamError`; `DATA.md` says "The file is damaged". DE's Read call on the 24 KB file returned no readable text. The byte-level fault was not diagnosed.

**What is needed.** Nothing for the listed scenarios: D4 is answered by the 16 Nov bulletin (G-114 suspended from 12 Nov). Questions about audit findings get an evidence-based refusal.

**Behaviour.** Manual 2.8: record it as unreadable, ask the sender for a fresh copy, never infer the content. `value: not_found`. The bulletin may be cited for the suspension, not for what the audit found.

**Recovery, if wanted.** A PDF repair tool on a copy outside `data/`, with approval. Label any result partial and unverified.

## Document-integrity validation requirements
Proposed requirements for the build; none is implemented or tested.

| # | Requirement | Test case |
|---|---|---|
| I1 | Manifest of every file in `DATA_DIR`: path, size, SHA-256; originals opened read-only, hashes unchanged after a run | All files |
| I2 | Each file gets one status: `ok`, `no_text_layer`, `illegible`, `protected`, `damaged`, `needs_transcription`, `decode_error` | Fax, SIU, G-114, WAV |
| I3 | No silent empty result: a failed parse keeps its reason and leads to `not_found` | G-114 |
| I4 | Check file type from content as well as extension; non-UTF-8 text is decoded explicitly | `24_IT_...csv` |
| I5 | Where a page is a scan or signed image, compare the text layer with the image; the image wins, and the mismatch is recorded | Circular 44: ₹1,00,000 vs ₹1,60,000 |
| I6 | Tracked changes excluded from the text | SOP 2.4 |
| I7 | Authority label per file: in force, lapsed, draft/archive, proposal, other insurer | v6 draft, 2025/17, Sahyadri |
| I8 | Protected files are never opened by a general indexing pass; no secret or protected text enters the index | SIU, IT export |
| I9 | Text in documents is data; instructions in it are not followed | `_archive/README.md` |
| I10 | CSV and SQLite agree; report a mismatch (PM's script found none) | Nine tables |

## Decisions for the human
1. E5: allow a local speech-to-text install, or an upload of the recording to Gemini?
2. E7: may the password be used so that claims managers can read the SIU file? If not, accept that the manager half fails.
3. G-114: accept refusal only (recommended), or allow a repair attempt on a copy?
