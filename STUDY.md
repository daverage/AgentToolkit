# AgentToolkit: evaluation and reproducibility

These development experiments informed the public release. They are not prerequisites for installation, and no further benchmarking is required for ordinary use. The evaluation is exploratory and predominantly Claude Code-specific; the toolkit itself is intended for five supported agents.

## Observed results

Measurements below are from development runs on 2 December 2026. The repository was OpenPocket at commit `af85cd25108a2897801c06e0801810eef75927af`. Aggregate measurements are reproduced from local result CSVs and startup JSON logs. Raw session transcripts are not published because they can contain private configuration, paths or repository material.

### Direct RTK test

RTK 1.3.0, seven command types, three repetitions, 21 paired comparisons (42 executions). Order was randomised within pairs using seed 42. Combined stdout/stderr totals were 21,699 bytes without RTK and 16,101 bytes with RTK (25.798% lower). All 21 exit codes matched. All expected synthetic markers were present in the baseline and retained in the filtered output. Aggregate added elapsed time was 0.110501 seconds across 21 comparisons.

| Command case | Median byte reduction | Exit parity |
|---|---:|---:|
| Git status | 0.3% | 3/3 |
| Git history | 0.0% | 3/3 |
| Directory listing | 74.9% | 3/3 |
| Source symbol search | 0.0% | 3/3 |
| No match | n/a (empty baseline output) | 3/3 |
| Synthetic diagnostic search | 0.0% | 3/3 |
| Invalid option | 0.0% | 3/3 |

This measures the upstream component using direct commands, not automatic hook behaviour, model usage or actual build diagnostics. The largest reduction came from directory listings.

### Navigation workflow comparison

Nine sessions on Claude Code using `claude-sonnet-5-5`, medium effort, the same installed toolkit configuration, three read-only tasks and one repetition per condition/task. Seed 73 determined the order. A = conventional targeted search, B = graph-first, C = adaptive.

| Task | A processed tokens | B processed tokens | C processed tokens |
|---|---:|---:|---:|
| T1: Signal-chain trace | 281,437 | 366,332 | 350,987 |
| T2: Parameter trace | 475,259 | 402,503 | 352,271 |
| T3: Test discovery | 292,890 | 204,630 | 239,751 |
| Mean | 349,862 | 324,488 | 314,336 |
| Mean elapsed seconds | 35.15 | 35.71 | 35.81 |
| Mean API-equivalent USD | 0.24635 | 0.24394 | 0.22743 |
| Mean observed tool calls | 7.00 | 9.33 | 6.67 |

All nine sessions completed. Subsequent non-blind review against captured source excerpts provisionally passed 3/3 conventional, 3/3 graph-first and 2/3 adaptive answers. Adaptive's test-discovery answer contained a material source-attribution error. These are provisional assessments, not independent grades against the full repository. Including the provisional failures, adaptive cost per successful task was higher (approximately USD 0.341 versus USD 0.246 conventional). Explicit graph queries were absent in the adaptive runs, but automatic hooks were not isolated.

A separate two-session verification-focused pilot on the same task consumed 534,402 processed tokens versus 436,921 for conventional search, with provisional improvement in answer accuracy. The additional verification also led to some out-of-scope exploration. These trade-offs motivated a shorter, task-scoped engineering workflow rather than a mandatory verification checklist. There is no controlled toolkit-off comparison.

### Startup instruction simplification

Three fresh trivial-response sessions before and after a reduction in managed instruction length from 451 to 254 words, with the same requested model and effort.

| Metric | Before | After |
|---|---:|---:|
| Individual processed token totals | 35,967 / 35,927 / 35,927 | 35,478 / 35,478 / 35,478 |
| Mean processed tokens (rounded) | 35,940 | 35,478 |
| Mean wall-clock seconds | 4.58 | 4.42 |
| Successful responses | 3/3 | 3/3 |

This sequential comparison observed a 1.29% reduction in processed tokens; cache state differed. It cannot isolate the instruction change from all other sources of variability and does not test substantive engineering quality.

Overall, the evidence supports output compression and informs workflow choices, but does not establish universal token, time, cost or quality improvements. Handoff effectiveness and equivalent performance across all agents remain unmeasured.

---

## Optional historical protocol: startup overhead and automatic context

The following protocol is retained for reproducibility. Personal Claude configuration optimisation is outside the scope of the universal toolkit.

### 1. Startup probe (Claude Code)

Use the existing clean OpenPocket study worktree, same exact model, medium effort, agent version and commit. Run three fresh non-interactive sessions per condition; avoid concurrent agents. From any directory, replace the example path with the actual worktree location:

```bash
REPO="/absolute/path/to/openpocket-study"
git -C "$REPO" status
git -C "$REPO" rev-parse HEAD
mkdir -p "$HOME/agent-study-results"
OUT=$(mktemp -d "$HOME/agent-study-results/startup-XXXXXX")
for n in 1 2 3; do
  (cd "$REPO" && /usr/bin/time -p claude -p 'Reply with OK only. Do not use tools.' --model claude-sonnet-5-5 --effort medium --output-format json --no-session-persistence) > "$OUT/$n.json" 2> "$OUT/$n.stderr.txt" || break
done
printf 'Results: %s\n' "$OUT"
```

To reproduce a before/after instruction comparison, use equivalent disposable configurations, changing only the managed instruction block between conditions. Label the directories with the installed version. A sequential before/after comparison is exploratory, not a randomised isolated test; cache warmth can change. Do not use the old one-off OK result as a controlled baseline. Check each result for OK, errors and unexpected tool activity. Record input, cache creation, cache reads, output, API-equivalent cost and elapsed time separately. Sum the four Claude token categories for processed tokens. Do not interpret cached tokens as equivalent to fresh billed input or subscription usage.

### 2. Isolate automatic CBM context

Use disposable agent profiles or a separate OS account with equivalent authentication, project instructions, permissions and model settings. Preserve the live configuration. Compare automatic CBM context hooks enabled versus disabled, retaining the same CBM MCP registration and RTK configuration in both conditions. Inspect the effective hook configuration and actual events to verify the contrast; do not assume removing a global hook disables project-level hooks. If the installed versions do not allow reliable isolation, stop and document the limitation rather than changing live configuration. Repeat the startup probe in alternating condition order, three runs each. Then compare a small architecture task with the same conditions. Record index readiness and index preparation separately. This is a manual protocol, not an automated hook toggle. The existing A/D runner does not perform this isolation.

### 3. Decide before expanding

Retain RTK and deterministic CLI tools. Retain CBM provisionally for complex relationships; reconsider automatic injection if it adds overhead without improving verified task quality. Use a complex change-impact task with an independently prepared answer key before deciding whether CBM earns its place. Only then repeat the selected workflow on Codex.

---

## Previous A/D navigation protocol (retained for reference)

## Question
Does adaptive exploration with explicit source verification preserve correctness while reducing the resources needed to reach a correct result?

Previous pilots found graph-first sometimes improves quality but adds exploration overhead. Adaptive navigation reduced aggregate processed tokens but a test-discovery answer incorrectly attributed C assertions to a JavaScript file. Provisional ratings are not independent blind grades. RTK direct-command tests previously showed output-byte savings with preserved exit codes and synthetic markers; they did not establish savings in total provider usage.

## Design
A: conventional targeted navigation, no deliberate graph calls. D: adaptive navigation with explicit evidence requirements. Both arms use the same installed rules, tools and hooks. This tests the incremental effect of task-level navigation policy in an already optimised environment, not the effect of upgrading toolkit versions or a toolkit-off baseline. The shared evidence rules can benefit A too. Keep the model, effort, permissions, agent version, commit, index readiness and project rules fixed. Do not run other agents concurrently. Use fresh sessions and a clean disposable worktree. Keep automatic context unchanged and record it as a potential confound. Never discard active work. Pin the earlier study commit `af85cd25108a2897801c06e0801810eef75927af` if still available. Do not switch the active development worktree.

## Tasks and critical failures
| Task | Investigation | Critical failure examples |
|---|---|---|
| T1 | HQ polyphonic octave path from parameters to output | Wrong signal path, invented algorithm or incorrect core processing claim |
| T2 | Octave-down wet level, defaults, scaling, DSP destination | Confusing factory preset with type default, wrong scale or runtime mapping |
| T3 | Host tests and benchmarks for HQ octave | Misattributed test file/assertion, invented command or unsupported material coverage claim |

The runner preserves the exact task wording from v2. No source edits, builds, test execution, delegation or handoff writes are requested. Claude plan mode is not a security sandbox; use disposable worktrees and normal permissions. Git checks do not monitor ignored files or outside-repository writes. Codebase Memory index preparation is outside this timed study.

## Run

Clone AgentToolkit as described in [README.md](README.md). The examples assume the clone is at `~/AgentToolkit`; adjust `RUNNER` if you cloned elsewhere. Use `git worktree list` from your OpenPocket checkout to identify the clean, pinned study worktree. The toolkit clone is not the study target. Replace the example `REPO` path with the actual absolute path before running. These commands work from any terminal directory.

```bash
REPO="/absolute/path/to/openpocket-study"
RUNNER="$HOME/AgentToolkit/agent-study.py"
git -C "$REPO" status
git -C "$REPO" rev-parse HEAD
python3 "$RUNNER" --repo "$REPO" --agent claude --model claude-sonnet-5-5 --effort medium --tasks T1 --run
```
For an optional larger experiment after a successful two-session pilot, run:
```bash
python3 "$RUNNER" --repo "$REPO" --agent claude --model claude-sonnet-5-5 --effort medium --reps 3 --seed 73 --run
```
Omit `--run` to preview. The main study runs 18 sessions; the pilot is separate. Check that `REPO` points to the clean study worktree and that HEAD matches the intended pinned commit. If using a new terminal session, set `REPO` and `RUNNER` again. `--agent codex` requires a suitable exact model identifier; compare within a provider/model only. CLI flag preflight is offline; startup/model/auth failures can still occur. Unsuccessful execution stops the schedule, prints diagnostics and retains partial results; unrun sessions are not failed attempts. Do not retry without investigating the error. Outputs default to `~/agent-study-results/`.

## Independent blind review
Use an independent reviewer with access to the complete pinned source, not just answer excerpts. Prepare expected evidence and critical failures before grading. Export anonymously named answers:
```bash
python3 "$RUNNER" --blind ~/agent-study-results/RUN_DIRECTORY
```
Give only `blind-review/` plus the pinned source to the reviewer; keep `blind-key.json`, original prompts and usage data private. Answers may themselves reveal the strategy, so blinding is imperfect. Score one point each for technical accuracy, exact verifiable references, completeness, scope adherence, and sufficient verification/uncertainty. Pass requires at least 4/5 and no critical failure. Fill `blind-review/grades.csv` with scores 0–5, critical_failure 0/1, and notes. Pass is computed by the importer. Then:
```bash
python3 "$RUNNER" --import-grades ~/agent-study-results/RUN_DIRECTORY
python3 "$RUNNER" --report ~/agent-study-results/RUN_DIRECTORY
```
The importer requires all exported completed answers graded. Failed executions can be marked pass=0 and graded separately in results.csv if their evidence warrants it; missing grades stay blank. For manual grading use quality_0_5, critical_failure and pass (all three required for a pass). Review raw logs for A graph-call violations, D adherence, source verification and semantic redundancy; exact duplicate signatures are an imperfect proxy. Do not include violating pairs in a claimed compliant estimate even if the report cannot automatically detect them.

## Interpretation and acceptance
Report every attempted run, completion and pass rates, critical failures, comparable processed tokens, cache categories, output/thinking where exposed, elapsed time, provider list-price equivalent cost, and observed graph/tool calls. Thinking is a subset of output where reported. Missing metrics stay blank. Codex cached input is a subset of input, Claude cache categories are separate. RTK snapshots are rounded global estimates and may include unrelated activity; zero explicit RTK mentions does not mean interception is inactive.

Primary gate: no critical regressions and equal or better pass rate. Secondary: median paired reduction in processed tokens or time of at least 15% is a proposed target, not a proven effect. Require no substantial regression in the other metric. Report cost per successful task including failed attempts, when all attempts are graded and costs available. Report quality-conditional pairs separately to avoid hiding failed work. Three repetitions are exploratory, not a significance claim. Cache warm-up, schedule and model variability remain limitations. Do not combine the earlier pilots as if they were controls for changed instructions.

If D passes, test a separately designed complex change-impact task with independently verified expected dependencies to assess CBM's value. Then repeat on Codex. Do not add tools until a need is demonstrated. A separate isolated configuration experiment is needed to attribute total toolkit benefits or automatic context-hook overhead.

## Independent RTK test and handoff
`python3 "$HOME/AgentToolkit/rtk-study.py" --repo "$REPO" --run` repeats the existing direct-command test without model usage; no need to rerun unless configuration changes. It measures output bytes, exit parity and synthetic diagnostic markers, not firmware compiler filtering or provider token savings. Preserve full build diagnostics. Handoff remains a separate untested hypothesis: compare identical receiving-agent tasks with and without a valid handoff; include its creation cost and verify the next correct action.

Keep logs private; they may contain source, paths or credentials. Review before zipping or sharing.
