# Enterprise Disrespect Engine v3.0.0 Qualification

## Current remediation qualification

This section records retained M8.2A implementation-worker qualification,
M8.2C independent review findings and subsequent M8.2D coordinator-led
remediation and qualification. M8.2C returned FAIL. The M8.2D results do not
retroactively change that verdict or constitute a new independent review.
Final findings closure, integrated regression and merge acceptance remain
pending. M8.2B and M8.2D.6 documentation changes run no application regressions.

### Uncommitted candidate identity

- Baseline/unchanged HEAD: `1cb02839dc203b79684b2af1a1b779bb29128ac5`.
- Branch: `fix/ede-cancellation-lifecycle`.
- Application version: 3.0.0; TextEngine compatibility: 0.4.0, both unchanged.
- Nine M8.2A executable/test paths differ from the baseline; four are new tests.
  The M8.2A qualified candidate contained 497 files.
- M8.2D corrects renderer teardown, adjusts two portable lifecycle fixtures,
  and adds a fifth new test module containing four teardown regressions.
  The final qualified source snapshot contains 498 files.
- M8.2B and M8.2D.6 reconcile documentation only. There is no remediation
  commit hash, merge, deployment, public release or final independent acceptance.

### Historical M8.2A retained Windows results

| Execution | Python | Passed | Scope |
|---|---|---:|---|
| Full TextEngine | 3.13.14 | 408/408 | Windows AMD64, supported Unicode stdio |
| Full EDE | 3.13.14 | 192/192 | Windows AMD64, legacy transport coverage retained |
| Primary full-suite total | 3.13.14 | 600 | Only the two complete suites above |
| Focused lifecycle/capture/encoding | 3.11.15 | 45/45 | Not complete version qualification |
| Focused lifecycle/capture/encoding | 3.12.9 | 45/45 | Not complete version qualification |
| Focused lifecycle/capture/encoding | 3.14.9 | 45/45 | Not complete version qualification |
| Applicable retained independent checks | 3.13.14 | 8/8 | Selected original review checks, not independent acceptance |
| Native Windows private-console scenarios | Across retained Windows runs | 20/20 | Four scenario designs repeated in qualification batches |

The 192 EDE identities comprise all 161 historical M7 identities plus 31 new
lifecycle identities; none of the old identities were removed. Full-suite
passes have zero failures, errors or skips. Focused/independent/native checks
overlap those suites and are **not added** to the 600 full-suite executions.

### Transport attribution, including the unsuccessful run

The initial full TextEngine invocation incorrectly forced cp1252 **stdio**.
It discovered 408 parent cases: 377 passed, 29 failed and two errored. unittest
reported 39 assertion-failure records because some parents had multiple failed
subtests; failure records are not additional discovered tests. That failed
execution and the original parser artifact are retained, not relabeled PASS.

An unchanged-source transport comparison returned 1 with UnicodeEncodeError
under cp1252 stdio and 0 under UTF-8 stdio for identical Unicode-producing
arguments. The complete unchanged TextEngine suite then passed 408/408 with
UTF-8 stdio, PYTHONUTF8=0 and preferred Windows encoding cp1252. Disabling
interpreter UTF-8 mode does not require a legacy stdio transport. Standalone
TextEngine Unicode artwork/help needs compatible stdout even when redirected.
EDE supplies its own UTF-8 transport; its full suite and focused checks retain
explicit cp1252/ASCII and UTF8-mode-disabled coverage. No TextEngine source,
typography or assertions were changed for the transport correction.

### Lifecycle behavior and native proof level

Recording-only main-thread SIGINT/SIGBREAK requests protect creation and
cleanup until cancellation can be raised at an ownership-safe checkpoint.
A normal constructor must return the child handle or fail without hiding a
started child. Captured streams get independent cleanup attempts, and primary
exceptions remain primary. Delivery allows a bounded cooperative opportunity
before forced owned-child termination/reaping. Parent reset is attempted only
for eligible colored TTY delivery; redirected/uncolored output remains free
of recovery ANSI, including NO_COLOR/TERM=dumb suppression.

Private-console Windows CTRL_BREAK scenarios cover capture/delivery creation
handoff and repeated events during cleanup. Each retained native receipt
observes the exact owned child OS handle signaled after reaping, parent status
130 and captured-stream closure where applicable; no accepted scenario needed
emergency controller cleanup. Creating-phase gates hold a Python handoff seam
after OS startup, not every instruction inside CreateProcess. Controlled
GenerateConsoleCtrlEvent CTRL_BREAK is **not physical Ctrl+C**.

Terminal recovery cases use a TTY-like observer and a real ANSI-emitting child.
The final portable fixtures use marker-driven cooperation on Windows and
actual production SIGINT delivery on POSIX. Forced fixtures deliberately
resist cooperative SIGINT. Repeated forced-cleanup cases establish child
readiness before requesting cancellation, retain the original request-count
assertion and verify the exact owned PID passed to forced termination.
These cases are not visual/physical terminal acceptance. A subsequent
genuine EDE presentation succeeded in the retained recovery check.

### Remaining limitations and acceptance boundary

- Capture-error wrappers retain cleanup notes on exception causes but may omit
  those secondary details from the wrapper notes printed by the CLI. Primary
  failure/status preservation is unaffected.
- Physical Windows Ctrl+C process exit status remains unverified; a later
  PowerShell LASTEXITCODE is not an independent OS-process exit observation.
- M8.2D includes fresh native Linux lifecycle qualification, but not a
  complete integrated Linux suite or a fresh full PTY cancellation matrix.
  Historical M7 Linux metrics are not reused as current acceptance.
- Complete Python 3.11/3.12 qualification remains outstanding. The earlier
  focused Windows Python 3.14.9 execution is also not a full suite.
- Handler restoration is bounded and best effort. A refused operation can
  leave a temporary handler installed; that failure is surfaced or noted.
  The corrected selected teardown seams do not establish protection against
  arbitrary asynchronous exceptions at every interpreter instruction.
- Arbitrary constructors concealing started handles, hostile cross-thread
  exception injection, competing signal-handler mutation and unreturning
  native/stream operations are outside the supported recovery contract.
- Nominal cleanup deadlines and finite retries are not hard real-time guarantees.
- Worker qualification, internal review and coordinator-led strict replay
  are not final independent remediation acceptance, merge authorization
  or release approval.

### Retained evidence references

These are host-local evidence paths, not bundled application files:

```text
G:/logs/IWOMM-M82A-20261206-100027
G:/logs/IWOMM-M82A-20261206-100027-VERIFICATION.json
G:/logs/IWOMM-M8-20261206-085700
```

The M8.2A SHA256SUMS fingerprint is:

```text
c1e970bf3a07c5975291de8fd9f09cf26854da0f004bfe43ebcce1e6d15bc46b
```

Source/result bindings: QUALIFICATION-SOURCE.json, RESULTS-RECONCILED.json,
commands.json, final-observations/PROCESS-RECEIPTS.json and retained raw logs in
that evidence directory. See its FINDINGS-CLOSURE.md, RED-GREEN.md,
REGRESSION.md, NATIVE-QUALIFICATION.md and INTERNAL-REVIEW.md for exact scope.
These receipts were verified and reused, not rerun for documentation changes.

## M8.2C independent review and M8.2D qualification

### Independent review disposition

M8.2C returned FAIL on the 497-file M8.2B candidate.

- M82C-001: interrupted handler restoration could replace a primary exception,
  leave a saved handler unrestored or discard a late cancellation request.
- M82C-002: the forced terminal fixture incorrectly required forced termination
  even when the production POSIX cooperative policy could legitimately succeed.

M82C-002 was the blocking Medium finding. M82C-001 was Low but was also
selected for correction before integration.

The original independent review, test sources, verdict and sealed evidence
remain preserved. M8.2D qualification does not rewrite the M8.2C result.

### Corrected lifecycle contract

Handler restoration retries selected interrupted operations and attempts each
saved handler independently. Existing primary exceptions are preserved.
Pending cancellation cannot silently turn into successful completion at the
qualified teardown seam. Restoration refusal is surfaced or recorded.

Four permanent teardown identities extend the earlier 192-test Windows
inventory to 196. No earlier test identity was intentionally removed.
Production code was corrected in renderer.py; subsequent POSIX portability
changes affected only test fixtures.

### M8.2D execution ledger

| Check | Result | Scope |
|---|---:|---|
| Teardown RED | 3 expected failures, 1 pass | Original Windows candidate |
| Teardown GREEN | 4/4 | Corrected renderer |
| Initial terminal and teardown qualification | 16/16 | Windows |
| Expanded lifecycle regression | 72/72 | Windows |
| Restoration failure controls | 3/3 | Windows, external controls |
| Independent strict replay | 23/23 | Windows, original selected test bytes |
| Native Linux cooperative stress | 20/20 | Repeated executions of one identity |
| Native Linux forced termination control | 1/1 | Existing terminal identity |
| Expanded native Linux lifecycle | 68/68 | ARM64, Python 3.14.7 |
| Final Windows fixture delta | 22/22 | AMD64, Python 3.13.14 |

These executions overlap each other and the historical full suites.
Do not sum them as distinct identities or complete regression totals.

The selected independent replay includes the original real-child restoration
reproduction with its unchanged assertions. Both saved handlers were restored
and the primary exception was preserved. Three original review tests were
excluded: the superseded late-request characterization, the inappropriate
Windows-to-POSIX marker bridge, and the unchanged capture-wrapper diagnostic
gap characterization. The selected replay is not a new independent review.

### Retained unsuccessful attempts

- The initial native Linux execution passed 67 of 68 cases. A repeated-cleanup
  fixture depended on forced termination although its child could accept SIGINT.
- A readiness-gated SIGINT-resistant fixture corrected that mismatch, retaining
  the 13-request assertion and checking exact owned-child forced termination.
  Both targeted ownership tests passed.
- A second expanded Linux execution passed 67 of 68 cases. Cooperative terminal
  termination returned -2 rather than the expected 130. Overlapping marker
  and SIGINT shutdown mechanisms were the suspected race.
- Restricting the cooperative marker to Windows removed that overlap.
  POSIX qualification then exercised the actual production SIGINT path.
- The first corrected stress harness falsely rejected a successful single test
  because it expected the plural unittest summary. Only the harness was
  corrected; the candidate fingerprints remained identical.
- The resumed run passed 20 cooperative stress executions, the forced control
  and all 68 expanded Linux tests.
- A transient SCP failure interrupted the return of Linux evidence. Recovery
  retrieved only the missing file and verified all six retained fingerprints.

The unsuccessful executions remain retained as failures or harness failures,
not relabeled successful full-suite runs.

### Exact final executable/test identity

The final M8.2D.5D snapshot matched all 498 native Linux candidate file
fingerprints before documentation reconciliation.

Key SHA-256 fingerprints:

- renderer.py:
  9a6e465966e94877e7c2a64101671208ad07222f1424d8fb04cc60d49e42f2db
- tests/test_lifecycle_ownership.py:
  f61f17a0bc58025675c8519897d0a55d296f9791fbec3025dfeb00a374be329b
- tests/test_lifecycle_terminal.py:
  facc1b82d6b3f220c6fe35be05d856a9b5a6e7b2fb7c0973741509855dc2d5cc
- tests/test_lifecycle_teardown.py:
  75a4fc87152c70a43baf62165b6db4321a948be8ff2b3280b74b1890b352aaa8

M8.2D.6 changes documentation only; executable/test identity is preserved.
The current full 196-case Windows inventory and corresponding Linux discovery
remain subject to complete integrated regression.

### M8.2D retained evidence

NETZACH host-local directories:

- G:/logs/IWOMM-M82C-20261206-141527
- G:/logs/IWOMM-M82D1-20261206-150450
- G:/logs/IWOMM-M82D2-20261206-150649
- G:/logs/IWOMM-M82D3-20261206-150801
- G:/logs/IWOMM-M82D4-20261206-152223
- G:/logs/IWOMM-M82D4B-20261206-152551
- G:/logs/IWOMM-M82D5D-20261206-153420

ARAKIEL host-local directories:

- /home/typezero/iwomm-m82d5.ZIny6OpT
- /home/typezero/iwomm-m82d5b.vszKj7pq
- /home/typezero/iwomm-m82d5c.xnDGvUSd
- /home/typezero/iwomm-m82d5cr.ZuZurEAK

M8.2C SHA256SUMS fingerprint:

    4984125bd900c795155b3e01f4b367413a7507c938cc0dcac336f65361388be4

Final disposition: coordinator qualification PASS within the recorded scope.
Independent final findings closure and integration acceptance remain pending.

## Historical M7 record

The remainder preserves the M7 qualification of its named implementation and
documentation-only descendants. It is not a qualification of the uncommitted
M8.2A changes. Linux/production preservation figures below remain historical
records; those remote receipts were unavailable to the later independent
reviewer and were not freshly corroborated by M8.2A or M8.2B.

Date: 2026-12-06

## Historical M7 candidate identity

Implementation:

    1e2cd80cc88799f7f36a2a232fa3f7778c478751

Parent integration baseline:

    39d44e59f21155c678640a2e6754dc5c51b06a9e

Feature branch:

    feat/enterprise-disrespect-engine

TextEngine compatibility version: 0.4.0.

Documentation-only descendants must preserve the qualified
implementation and test files.

## Historical M7 native environments

| Environment | NETZACH | ARAKIEL |
|---|---|---|
| Operating system | Windows 11 | Arch Linux ARM |
| Architecture | AMD64 | ARM64 |
| Python | 3.13.14 | 3.14.7 |
| Native launcher | PowerShell 7.6.10 | Bash 5.3.15 |

Windows final regression ran with Python UTF-8 mode disabled
and preferred encoding cp1252.

## Historical M7 final automated regression

| Suite | Windows passed | Linux passed | Linux skipped |
|---|---:|---:|---:|
| TextEngine | 408 | 408 | 0 |
| EDE | 161 | 143 | 18 |
| Total | 569 | 551 | 18 |

Combined passing test executions: 1,120.

Failures: zero.

The additional focused five-test CLI cancellation executions
are not added to the combined full-suite total.

The 18 Linux skips are expected Windows-specific EDE tests.

## Historical M7 cancellation defect and correction

Native Linux foreground-terminal interruption originally
caused TextEngine to emit an unhandled KeyboardInterrupt
traceback while EDE reported cancellation.

The defect was reproduced in four standalone scenarios:

- Rows without color.
- Rows with ANSI color.
- Typewriter without color.
- Typewriter with ANSI color.

The correction handles KeyboardInterrupt at the TextEngine
CLI entry boundary and exits with status 130.

Typography and presentation algorithms were unchanged.

Five permanent regression tests were added for cancellation,
success and failure status preservation, unrelated exception
propagation and CLI entry-block import behavior.

The corrected standalone renderer passed all four native
cancellation scenarios.

## Historical M7 integrated Linux cancellation

The corrected EDE and genuine sibling TextEngine runtime
were executed through the native Bash launcher in isolated
pseudo-terminals.

| Scenario | Passed |
|---|---:|
| Rows without color | 3/3 |
| Rows with ANSI color | 3/3 |
| Typewriter without color | 3/3 |
| Typewriter with ANSI color | 3/3 |

Total scenarios: 12/12.

Lifecycle assertions: 144/144.

Each qualified interruption returned 130, emitted exactly
one EDE cancellation diagnostic, avoided tracebacks and
renderer error diagnostics, preserved the expected color
policy, closed the terminal and left no observed active
renderer process.

No forced harness cleanup was required.

Measured cancellation latency:

| Measurement | Milliseconds |
|---|---:|
| Minimum | 36.422 |
| Mean | 40.965 |
| Maximum | 43.550 |

Application recovery passed after the cancellation matrix.

## Historical M7 windows interactive acceptance

The final candidate passed native PowerShell launcher smoke
checks, theme diagnostics and interactive presentation.

Direct TextEngine and integrated EDE row animation completed
in approximately 6.606 and 8.064 seconds respectively,
using a one-second animation delay.

Physical Ctrl+C during direct EDE invocation interrupted
a colored row presentation before completion and displayed
the expected cancellation diagnostic without a traceback.

The PowerShell session survived. Subsequent inspection found
no matching EDE or TextEngine processes. Version inspection
and another presentation succeeded.

The manual checklist reported successful cancellation in
all four animation and color combinations. However, the
initial four accompanying transcripts showed completed
presentations and exit status zero.

Consequently, only the later physical colored-row
interruption is treated as transcript-verified cancellation.

PowerShell reported LASTEXITCODE=0 after that interruption.
The underlying Python process exit status was not independently
measured during the physical Ctrl+C session.

## Historical M7 earlier supplemental evidence

Earlier development candidates underwent additional native
Windows cancellation checks using controlled CTRL_BREAK
events and renderer fixtures, as well as native Linux width,
terminal capability, launcher and output-policy checks.

These checks informed implementation remediation but are
not counted as fresh final-candidate regression executions.

## Historical M7 preservation

- All 56 qualified candidate source fingerprints preserved.
- All five inspected installed ARAKIEL production files preserved.
- Local protected branches preserved.
- Remote main and separate TextEngine feature branch preserved.
- Clean implementation worktrees on NETZACH and ARAKIEL.
- No production installation performed.

An initial isolated regression snapshot generated four Python
bytecode cache files. All 489 original snapshot files remained
unchanged. The extra files were classified as test-generated
bytecode rather than source modifications.

Subsequent qualification explicitly propagated
PYTHONDONTWRITEBYTECODE=1 to child processes.

## Historical M7 evidence locations

These are retained local development evidence directories,
not files distributed as part of this repository.

NETZACH, final regression:

    %TEMP%/EDE-M77C5B2-cc73e81907bf4fb2b7b0f3da4009fd0b

ARAKIEL, isolated correction:

    $HOME/ede-m77c4a.PAJRnCIN

ARAKIEL, complete isolated regression:

    $HOME/ede-m77c4ar.6Vdetpim

ARAKIEL, permanent correction regression:

    $HOME/ede-m77c4b.jqnDOX9R

ARAKIEL, integrated native cancellation:

    $HOME/ede-m77c5a.RyoDy9kH

ARAKIEL, commit and synchronization receipt:

    $HOME/ede-m77c5b1.SbxbVj5p

## Historical M7 remaining limitations

- Windows physical Ctrl+C process exit status remains unverified.
- All four Windows physical cancellation combinations are not
  independently transcript-verified.
- Multiple interrupts during one cleanup operation are not qualified.
- Process-creation interruption races are not comprehensively qualified.
- Cancellation measurements do not establish hard real-time guarantees.
- Automatic truecolor capability negotiation is outside this milestone.

## Historical M7 disposition

Full automated regression: PASS.

Linux integrated cancellation: PASS.

Windows interactive presentation, observed physical interruption
and post-cancellation recovery: PASS within the recorded scope.

Windows physical cancellation exit-code verification: OPEN.

Development documentation may proceed with these limitations
recorded. This record does not authorize public release,
main-branch integration or production deployment.
