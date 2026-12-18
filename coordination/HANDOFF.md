# Handoff (19 Dec 00:50)
Done: six agents live; readiness and the DEV->REV->QA simulation (SIM-003) passed. Evidence in STATUS.md.
Pending: APR-001. No implementation is authorized.
After a G4 approval: record it in APPROVALS.md, then start DEV with `coordination/start_agent.sh DEV --resume`
(first `hc kill ragnarok-dev; hc rm ragnarok-dev` if it is running) so DEV gets app/ and tests/ access.

## Known limits of the controls
- Technical: each agent's permission file (~/.ragnarok-agents/<ROLE>.json) denies writes outside its folders.
- Procedural: the PM session has no such file; "only the human approves" rests on AGENTS.md and APPROVALS.md.
- DEV's unlock checks for any `APPROVE G4 TASK-` row, not the specific task.
- Shell commands outside the deny list wait for a human prompt in the agent's terminal.
