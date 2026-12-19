# Local evidence recheck, 19 Dec 2026

## E5

The E5 row in .venv/final-recheck.jsonl returned not_found, zero sources,
236 ms, no runner error. The .venv/integrated-recovery.jsonl row matched an
accepted scenarios/key.jsonl value with three sources in 1321 ms.

Local extraction only, fresh in-memory cache per condition, same WAV,
project Python and HF_HUB_OFFLINE=1. Default environment produced empty
audio_text in 299 ms (FAIL). Setting HF_HOME to the absolute project
.venv/hf directory produced text in 1342 ms. The local complaint helper
matched an accepted E5 value with three sources (PASS). No API rerun.

app/evidence.py requires cached tiny.en and suppresses worker failures.
app/complex_docs.py returns missing without citations when no recording
matches. Model cache visibility reproduces the symptom. The original
server environment is absent from the result row, so causation remains
unconfirmed. Set HF_HOME on the serving process before launch and verify
the official result independently.

## Damaged audit

data/documents/22_Garage_Audit_G-114_Nov2026.pdf is 24,533 bytes with
30 object starts and 29 ends. No conventional xref, trailer, startxref
or EOF markers. Consistent with truncation. No repair or findings inferred.
Manual 2.8 as recorded in discovery/BLOCKERS_DE.md supports not_found
and requesting a fresh copy.

## E7

.venv/final-recheck.jsonl and .venv/integrated-recovery.jsonl both show
E7a manager not_found with zero sources and E7b executive refused with
zero sources. app/complex_docs.py routes SIU requests to missing or deny.
Manager recovery remains BLOCKED. APR-005 requires explicit credential
authorization and none was established. No IT export or protected file
access. No independent verification or acceptance claimed.
