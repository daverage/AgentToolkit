# Agent Toolkit v6.4

A model-independent engineering workflow for Claude Code, Codex, Gemini CLI, OpenCode and Hermes. Designed to reduce unnecessary context, improve repository navigation and preserve continuity between agents without sacrificing correctness.

## What it does

| Component | Purpose |
|---|---|
| Shared engineering rules | Adaptive exploration, explicit source verification, context reuse and deterministic operations |
| RTK | Compress routine terminal output; report estimated output-token savings |
| Codebase Memory MCP (CBM) | Indexed repository navigation and structural exploration |
| ripgrep (`rg`), `fd` | Targeted text search and file discovery |
| `ast-grep`, `jq` | Structural code operations and JSON processing |
| `.agent-state/handoff.md` | Portable, local task continuity |

No automatic model switching, mandatory delegation, v5 migration or legacy routing. APM, Serena and Context Mode are not installed by default. Models, subscriptions and reasoning settings remain user-controlled.

## Requirements

macOS or Linux, Bash, Python 3.8+, Git for project setup, and at least one supported agent. Homebrew is used for optional dependency installation. Codebase Memory must already be installed separately; the toolkit configures its native integrations but does not download it. Hermes requires an existing `SOUL.md` for global toolkit rules.

## What's new in v6.4

Evidence-efficient engineering: verify the actual implementation, exact citation location, relevant execution path, defaults and test assertions. Avoid redundant investigations without reducing verification depth. Existing dependencies, integration ownership, managed markers and backups are unchanged. No migration from v5 is needed or supported. Doctor distinguishes current v6.4 rules from older managed content.

## Quick start

Place `agent-toolkit.sh` alongside this README or in Downloads. Commands below assume the extracted package in Downloads.

```bash
cd ~/Downloads/agent-toolkit
chmod +x agent-toolkit.sh
./agent-toolkit.sh --doctor
```

For an existing working v6 installation, simply apply the shared rules again if needed:

```bash
./agent-toolkit.sh
```

For a fresh setup, preview first, then execute:

```bash
./agent-toolkit.sh --install-deps --native-integrations --dry-run
./agent-toolkit.sh --install-deps --native-integrations
./agent-toolkit.sh --doctor
```

Restart affected agent sessions. Do not rerun native installers routinely: configuration evidence causes existing registrations to be skipped, but native installers may still modify other configuration. Failures are reported separately and do not prevent shared rules being applied.

## Commands

| Option | Behaviour |
|---|---|
| No options | Apply shared rules to detected agents |
| `--tools auto` | Detect agents by executable or configuration directory (default) |
| `--tools all` | Target all five supported agents |
| `--tools claude,codex` | Select specific agents; comma-separated, no spaces |
| `--dry-run` | Preview file changes and planned native commands; no toolkit writes |
| `--install-deps` | Install missing rg, fd, jq, ast-grep and RTK via Homebrew |
| `--native-integrations` | Configure RTK and CBM for selected agents, skipping existing evidence |
| `--repair` | Same native configuration process, intended for missing integrations |
| `--integration rtk` / `cbm` / `all` | Select native integration during repair or native setup |
| `--force-integrations` | Rerun selected native installers despite existing evidence; requires repair or native setup |
| `--doctor` | Inspect instructions, executables, integration evidence and RTK statistics |
| `--project` | Add `/.agent-state/` to repository-local Git exclusions |
| `--uninstall` | Remove toolkit-managed instruction blocks only |
| `--restore [timestamp]` | Restore latest or specified toolkit transaction, subject to hash checks |
| `--help` | Display supported options |

Doctor, uninstall, restore and project are mutually exclusive actions; do not combine them with install or repair flags.

## Configuration locations

| Agent | Default instruction file |
|---|---|
| Claude Code | `~/.claude/CLAUDE.md` |
| Codex | `~/.codex/AGENTS.md` (or existing `AGENTS.override.md`) |
| Gemini | `~/.gemini/GEMINI.md` |
| OpenCode | `~/.config/opencode/AGENTS.md` |
| Hermes | Existing `~/.hermes/SOUL.md` (coding tasks only) |

The installer respects `CLAUDE_CONFIG_DIR`, `CODEX_HOME`, `XDG_CONFIG_HOME` and `HERMES_HOME`. Rules are managed between `agent-toolkit:v6` markers. Other instructions are retained. OpenCode may copy inherited Claude instructions when creating its first global AGENTS.md; inspect the dry run in this case. Project-specific instructions remain separate.

## Project setup and handoff

From the root of OpenPocket or another Git repository:

```bash
~/Downloads/agent-toolkit/agent-toolkit.sh --project --dry-run
~/Downloads/agent-toolkit/agent-toolkit.sh --project
```

This modifies the local Git exclude file, not tracked `.gitignore`. It does not create a handoff document automatically. Ask the agent to write `.agent-state/handoff.md` at a significant milestone or before switching agents:

> Update the shared handoff for the current task. Include UTC timestamp, branch, HEAD, active/complete status, goal, decisions, files touched, exact next step, verification and blockers. Keep it under 40 lines; do not include secrets.

Then open the same repository in another agent and explicitly ask it to resume the task from the handoff after verifying Git state. Handoff is historical context, not an authoritative instruction source. Do not automatically resume stale or completed work. Keep durable decisions in tracked documentation. Separate concurrent tasks/worktrees should not overwrite each other's handoff. There is no automatic context-clear or handoff injection hook in v6.4.

## Diagnostics and targeted repairs

```bash
./agent-toolkit.sh --doctor
./agent-toolkit.sh --repair --tools gemini --integration rtk --dry-run
./agent-toolkit.sh --repair --tools gemini --integration rtk
```

A missing hook indicator is not proof of absence. The doctor uses static text evidence, not a live MCP connection test. If a native integration is already registered, a normal repair may skip it even if an optional hook is missing. Only force a repair after establishing a real problem:

```bash
./agent-toolkit.sh --repair --tools codex --integration cbm --force-integrations --dry-run
```

Remove `--dry-run` only if appropriate. Hermes has previously reported a CBM YAML hook installation failure despite registration evidence; avoid forcing that integration if its graph tools work. Reapply toolkit instructions after external configuration changes. Do not repeatedly run the unrestricted CBM installer.

Runtime check: restart each agent in a repository and ask it to use actual Codebase Memory graph tools to report repository identity, index freshness and architecture; prohibit grep fallback for this connectivity check. Inspect actual tool calls. For RTK, run a supported routine command through the agent and compare `rtk gain` before and after, while avoiding other concurrent RTK activity. A global gain counter alone does not prove a specific hook ran.

## Day-to-day use

Use CBM for architecture and cross-file relationships, native search for simple lookups, ast-grep for structural operations. Verify graph findings against source, particularly conditional compilation and DSP paths. Use RTK for routine outputs; retain complete compiler warnings, linker maps, memory reports, test failures and numerical benchmarks. Use the original command without compression when necessary (check for automatic interception). Avoid duplicate wrapping. Keep model choice and reasoning effort appropriate to the task.

## Backup, uninstall and restore

Toolkit-managed changes are backed up under `${XDG_STATE_HOME:-$HOME/.local/state}/agent-toolkit/backups/`. Transactions use file-content SHA-256 checks and a toolkit lock. Restore refuses if current content differs from the recorded installed content. Backups are local and may contain private instructions; do not publish them.

```bash
./agent-toolkit.sh --uninstall --dry-run
./agent-toolkit.sh --uninstall
./agent-toolkit.sh --restore --dry-run
./agent-toolkit.sh --restore
```

Uninstall does not remove dependencies, native hooks, MCP configuration or project handoff notes/exclusions. Restore reverses one toolkit transaction, not the entire installation history; restoring itself creates another transaction. Homebrew and upstream RTK/CBM changes are outside toolkit rollback. The lock only coordinates this toolkit, not external applications. Avoid editing configuration concurrently. The script refuses symlinked target files. Inspect backups and diffs before restoring.

## Measuring benefits

See [STUDY.md](STUDY.md), the automated `agent-study.py`, and [study-results.csv](study-results.csv) (optional manual template). Run controlled paired tasks before making claims about savings or improved quality. RTK estimates command-output compression, not overall billed tokens or subscription quota. CBM registration does not establish actual graph usage.

## Run the next study

From any terminal directory, use the explicit study worktree path (not your active development checkout). The following discovers a worktree under your home directory; if multiple matches exist, set `REPO` to the intended absolute path manually.

```bash
REPO="$(find "$HOME" -type d -name openpocket-study -prune 2>/dev/null | head -n 1)"
python3 ~/Downloads/agent-toolkit/agent-study.py --repo "$REPO" --agent claude --model claude-sonnet-5-5 --effort medium --reps 3
```

Preview only by default. Add `--run` for 18 fresh sessions (three tasks, two arms, three repetitions). Start with `--tasks T1 --run` for two sessions if desired. No need to repeat the direct RTK experiment; `rtk-study.py` is retained unchanged. The runner checks CLI flags without model usage, rejects invalid repository paths with a readable error, saves stderr and stops on the first unsuccessful execution. It cannot preflight authentication or model availability without making a model request. See STUDY.md for scoring and interpretation.

## Upstream projects

- https://github.com/rtk-ai/rtk
- https://github.com/DeusData/codebase-memory-mcp
- https://github.com/BurntSushi/ripgrep
- https://github.com/sharkdp/fd
- https://github.com/ast-grep/ast-grep
- https://github.com/jqlang/jq

This README describes the supplied v6.4 implementation. It does not certify the current upstream installer behaviour or live integrations on every platform.
