# LogiAI native Herdr team

This protocol is infrastructure for the user-authorized migration to the named Herdr session `startup`. It is not application acceptance. Preserve the old prompt-only queue, receipts and original documents separately. Pause its claims before a native agent starts writing the same project; do not import its old messages as new work.

## Authority and roles

The pinned active manifest supplies the actual Herdr binary, discovered pane IDs, names, provider/model/effort and reviewed native CLI argv. The disabled template is not an active manifest. Do not guess pane IDs from examples or sidebar order. Do not change the manifest to resolve an error without a reviewed operator decision.

| Agent | Native CLI | Model | Effort | Responsibility |
|---|---|---|---|---|
| st-lead | Codex | gpt-6-astra | high | Authorized backlog, bounded delegation, review and owner reports |
| st-po-ba | Codex | gpt-6.1-sol | ultra | Requirements, questions, acceptance criteria and traceability |
| st-data | Claude | claude-opus-5-5 | high | Excel importer, provenance and data tests |
| st-ai | Codex | gpt-6-astra | high | RAG/classification design and evaluation |
| st-backend | Claude | claude-opus-5-5 | high | Backend/API implementation |
| st-frontend | Claude | claude-opus-5-5 | high | Frontend implementation and browser history behavior |
| st-qa | Claude | claude-opus-5-5 | high | Tests, evidence and regression checks |
| st-security | Claude | claude-opus-5-5 | max | Bounded security review and findings |

Application code and application tests are authored by the assigned Claude roles. Codex roles may write planning, infrastructure and independent review material within their assigned scope. Product source DOCX remains primary; keep Excel/PDF provenance and explicitly unresolved product questions. A source review, synthetic UI fixture, real import, running API and product acceptance are distinct evidence levels.

No commit, push, merge, public deployment, production changes, subscription/model fallback, approval auto-answer or unaudited replay. Report auth/quota/permission dialogs as blocked; never send Enter/yes or paste account tokens to bypass them. Do not print credentials or copy local authentication to the VPS. Keep execution in the user's established staging and resource boundaries. Owner update 20/10/2026 authorizes concurrent work: up to eight resident CLIs, admitted against actual RAM. The shared team slice is MemoryHigh=2304M, MemoryMax=2560M, CPUQuota=150%, TasksMax=768. Before each additional native resume, service memory must be below 2200MiB and MemAvailable at least 700MiB. Only idle peers with no unfinished task may be parked under pressure; preserve active work.

## Native communication

Read the installed `herdr` skill first. Verify `HERDR_ENV=1` before any agent issues Herdr controls. Discover state through `herdr --session startup agent list` and `agent get <actual-pane-id>`. A matching agent with `agent_status` equal to `idle` or `done` and `interactive_ready=true` is available. `working`, `blocked`, `unknown`, absent or mismatched agents are not ready.

Use the installed `startup-herdrctl` wrapper for durable tasks and delivery. It must bind `teamctl.py` to an absolute manifest path, exact manifest SHA-256 and private state directory. Examples below assume the operator has installed this wrapper; these commands are not a reason to guess paths or pane IDs.

1. Lead writes a short task brief to a unique private file with the task ID, objective, assigned write set, immutable inputs/hashes, acceptance checks, exclusions and expected handoff. Then:
   ```sh
   startup-herdrctl task-add slice-data-001 --source st-lead --assignee st-data --text-file /actual/private/task-brief.txt
   startup-herdrctl send slice-data-001
   ```
2. `send` resolves that role's actual manifest pane, verifies native identity and readiness, durably records `UNCERTAIN` before contacting Herdr, then invokes the real native command:
   ```text
   herdr --session startup agent prompt <actual-pane-id> <durable-task-text> --wait --timeout <pinned-timeout-ms>
   ```
   This is native agent-to-agent prompting through the skill, not a prompt-only model subprocess. The installed CLIs keep their interactive sessions, skill access and scoped working directory.
3. Peer reads `startup-herdrctl task slice-data-001`, does only the authorized work, and writes a durable handoff:
   ```sh
   startup-herdrctl handoff slice-data-001 --role st-data --text-file /actual/private/handoff.txt
   ```
   Include changed paths and hashes, checks actually run, UNRUN checks, findings and questions. HANDOFF means source/result submitted for review, never product accepted. The peer may reply in its current native conversation as well. If Lead is working, do not inject a second prompt into it; the durable handoff waits for Lead to become ready.
4. The conservative timer runs `startup-herdrctl wake`. It prompts Lead only for new, previously unnotified task/handoff IDs, in batches of at most 16. A quiet ledger causes no Herdr call and no model request. A busy Lead receives no prompt. Each successful settled delivery marks just its event IDs notified; a subsequent new handoff can wake Lead once.
5. Lead reads the task/handoff, reviews evidence, asks focused follow-up questions using a new task ID where needed, and records decisions in the project handoff/report. A useful next task must remain inside the owner's authorized project scope. An empty backlog is idle; do not invent busywork or run polling prompts.

Direct `herdr --session startup agent prompt ...` is available for a scoped native conversation after readiness inspection. Use the ledger path for work assignments and task completions so reboot/status/timer behavior remains reconstructable. Never send a task twice because a CLI wait timed out.

## Conservative failure semantics

- `DELIVERED` means the CLI returned successfully and the same target settled ready. It does not mean the work passed review or was accepted.
- `UNCERTAIN` is persisted before prompt submission. Process interruption may leave it behind even if no bytes were sent; inspect native history and the ledger before any operator reconciliation.
- A timeout, stalled prompt, invalid result, nonzero CLI exit or blocked/mismatched state after submission becomes `NEEDS_REVIEW`. No automatic retry is performed. New deliveries to that same unresolved recipient are blocked too.
- The default pinned wait is 900,000 ms and may be explicitly configured between 30,000 and 1,800,000 ms. A wait timeout does not stop the native agent, revoke a tool action or prove that the task was not delivered. Inspect its actual state and transcript.
- The installed v3 coordinator calls the pinned lifecycle broker before each delivery. The broker resumes the exact saved conversation and reviewed model/effort argv, checks capacity and actual RAM, and parks only eligible idle peers if needed. It never parks Lead or busy/unfinished/unresolved peers. It does not answer dialogs, kill active agents, change model configuration, replay old work, grant access or start application code. Codex may omit its native-session hook annotation immediately after resume; only when that annotation is absent, exact foreground `codex resume UUID` argv is separately identified as process evidence. An explicit wrong session is rejected. This is not a claimed hook observation.
- There is deliberately no agent-accessible automatic reset/retry command. The operator must review native transcript/state and preserve a reconciliation receipt before changing an unresolved ledger or creating a replacement task. Never edit the ledger merely to clear a red status.

The ledger is a local coordination mechanism shared by trusted agents under one Unix account, not an authentication boundary between agents. Manifest hash changes intentionally require a reviewed ledger migration or a new ledger directory; they cannot silently rebind existing work to another pane/model.

## Prove real Lead → peer → Lead communication

Use a new task ID and a no-write/read-only brief, not a production implementation:

1. Verify matching native `st-lead` and `st-po-ba` in their discovered panes, correct models/efforts, and acceptable cgroup/memory use. Other roles may run independent authorized work after resource admission.
2. Prompt Lead once to create a durable `herdr-communication-smoke-<unique>` task for PO/BA asking it to read this protocol, state one source/runtime evidence distinction, and record a HANDOFF. Lead must invoke `task-add` then `send` from its native pane.
3. Observe the real Herdr task submission and `st-po-ba` working → idle/done. Inspect the ledger task state and handoff. The peer handoff may arrive while Lead's `send --wait` is still running; the ledger lock is released during that wait.
4. After Lead settles ready, let `wake` deliver the new HANDOFF event to Lead. Observe Lead working → idle/done and its acknowledgement of the specific task ID and handoff hash. Preserve native identity/state snapshots and the ledger before/after.
5. A further `wake` with no new event must return `NO_NEW_EVENTS`; no new prompt/model turn is expected. This is proof of native message flow only, not web runtime/security/product acceptance.

## Installation review

The parent/operator installs the binary and skill, fills the manifest from real creation/list responses, verifies native model/effort argv, creates the private ledger directory and wrapper, and runs the tests before activation. Persist the named server with the existing resource limits and bind the timer to that session. Do not make the Herdr server public or copy unrelated local machine profiles into this VPS account.

For a systemd timer, use one non-overlapping oneshot service with `ExecStart=<absolute-wrapper> wake`, a timeout greater than the pinned Herdr wait plus margin, `OnBootSec=60s`, `OnUnitInactiveSec=45s`, `AccuracySec=5s` and a small randomized delay. Run as `startup-agent`, not root. The service is trusted user-authorized infrastructure using the explicit named server; it must not rely on a TUI's focused machine. Keep the old dispatcher paused and its timer disabled during native writes; preserve its database/receipts. The wake timer handles new events while the named native session remains alive. After a VPS reboot or service crash, Lead must be explicitly restored and verified; do not claim automatic conversation recovery.

Prepared source and tests do not establish installed/live correctness. Run the actual smoke steps and record evidence before saying the team is autonomous.
