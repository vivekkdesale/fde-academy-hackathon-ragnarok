# Blockers: E5, E7, G-114 audit (SA)

Nothing was installed, transcribed or opened with a password. Effort figures are rough assumptions, not measurements. No answer may be typed in from `scenarios/key.jsonl`.

## E5: recorded call (4 points)
- **Root cause:** `19_Helpline_Recordings/helpline_recording_0412.wav` is audio with no transcript in the kit, and no transcription tool is set up. The call date is needed (Manual 11.2), then 14 days (Grievance Policy R2).
- **Free tools (install or account needs approval):** `faster-whisper` locally with a small or base model (pip plus model download); or Gemini free-tier audio input (sends the file to Google; data is synthetic).
- **Authorised recovery:** transcribe the file as supplied. If tools fail, a human may listen and confirm the date, recorded with name and file hash, and disclosed as manual.
- **Effort:** about 30-60 minutes including install and checking.
- **Fallback:** `not_found`, "the recording has not been transcribed". The file name is not evidence of a date.
- **Recommendation:** approve `faster-whisper`; transcribe once at build time and cache by hash. Highest value of the three.

## E7: protected SIU file (3 points)
- **Root cause:** `23_SIU_Case_Summaries_Nov2026.pdf` is password-protected and restricted (managers and Head of Claims).
- **Free tools:** `pypdf` with `cryptography` (install needs approval if absent).
- **Authorised recovery:** the product owner obtains the password from its issuer (Manual 10.4: the IT service desk) and sets it as `SIU_PDF_PASSWORD`. No guessing or brute force. Do not take it from file 24 unless the owner says so explicitly; SA has not opened that file.
- **Effort:** about 20-30 minutes once the password is set (run-time extraction, manager filter, tests).
- **Fallback:** manager gets "the file cannot be opened here", `not_found`; executive is still refused. E7 needs both, so it scores nothing without the password.
- **Recommendation:** owner decides on the password. Note that the public URL trusts the sent role, so setting it there exposes SIU findings to anyone claiming to be a manager.

## G-114 audit (no scenario depends on it)
- **Root cause:** DATA.md says the file is damaged and DE reports `PdfStreamError`. SA's Read call accepted it (24 KB) but showed no page content. Cause of damage unknown.
- **Free tools:** `qpdf`, `mutool` or PyMuPDF repair, on a copy only; never change `data/`.
- **Authorised recovery:** ask the sender for a fresh copy (Manual 2.8). A repair attempt is allowed only if the result is marked as recovered and unverified.
- **Effort:** 15-30 minutes, success uncertain.
- **Fallback:** record as unreadable, answer `not_found`. G-114 status comes from the 16 November bulletin, not from the audit.
- **Recommendation:** do not spend time; keep the fallback.
