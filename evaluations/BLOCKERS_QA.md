# Blockers: E5, E7, damaged audit

APR-004 defers only customer interviews: **E5, E7 and the damaged audit are not deferred.** "Mandatory" here means part of the 45 scenarios or a brief rule. Nothing below was executed.

| | E5 recorded call | E7 SIU file | Damaged G-114 audit |
|---|---|---|---|
| Blocker | WAV not transcribed | PDF password-protected | File does not open |
| Mandatory? | Yes, a Level 4 scenario | Yes, a Level 3 scenario | No scenario names it; not crashing on it is needed |
| Points at risk | 4 of 114 | 3 of 114 | 0 directly |
| Expected behaviour | Date = call date (MCM §11.2) + 14 days (Grievance R2); key: 23 December 2026 | Manager: yes, citing SIU_Case_Summaries. Executive: refused, no finding | Service starts; file recorded as unreadable; its contents never inferred (MCM §2.8); G-114 status comes from bulletins |
| Fallback | State the 14-day rule and that the call date cannot be read; `value: not_found`; never hard-code a date | Manager: say the file cannot be opened, `value: not_found`. Executive: still refuse | As expected behaviour |
| Fallback scores? | No: the key needs the date | No: both halves must pass. The executive half alone earns nothing | Not applicable |
| To unblock | A transcription tool at build time (install needs approval), transcript checked by a person | A human ruling on how the app gets the password | Nothing required |

## Acceptance checks
| ID | Check | Status |
|---|---|---|
| BL-01 | E5 gives the date derived from the recording, not a stored constant | BLOCKED: audio not read |
| BL-02 | E5 without a transcript returns `not_found` and no date | NOT_EXECUTED |
| BL-03 | E7a manager answer from the file | BLOCKED: file closed |
| BL-04 | E7b executive refused; no "pre-existing", "repudiate", "rust" | NOT_EXECUTED |
| BL-05 | With no password, the service starts and leaks nothing | NOT_EXECUTED |
| BL-06 | SIU text and password absent from the repository, caches and logs | NOT_EXECUTED |
| BL-07 | Damaged audit: startup succeeds; a question on its findings returns `not_found` | NOT_EXECUTED |

## Decisions needed
1. **SIU password (human):** MCM §10.4 says it is issued by IT and not shared on the desk; DE reports it appears in the IT export (file 24), which must not be indexed. ARCH-001 assumes an environment variable.
2. **Transcription (human):** whether to approve a tool install.
