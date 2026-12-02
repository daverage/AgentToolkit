# AgentToolkit

**Less unnecessary context. Better repository navigation. Consistent engineering workflows across AI coding agents.**

AgentToolkit brings a small set of complementary developer tools and shared engineering instructions to Claude Code, Codex, Gemini CLI, OpenCode and Hermes. Install it alongside the agents you already use, keep your preferred models and permissions, and work across repositories with a consistent approach to searching, editing, testing and handing work over.

It is a configuration toolkit, not another coding agent, model router or orchestration framework. It aims to minimise the work required to reach a correct, verified result, rather than simply minimise token counts.

## Why use it?

Coding agents can spend significant context on verbose terminal output, repeated repository searches and rediscovering previous decisions. AgentToolkit addresses these problems in three ways:

- **Reduce noise:** compress supported routine terminal output with RTK while retaining important diagnostics.
- **Find relevant code:** use fast text and structural search for straightforward lookups, and indexed code relationships for more complex investigations.
- **Maintain continuity:** use a common engineering workflow and a portable, repository-local handoff when switching agents or resetting context.

## What is included?

| Component | What it does | Why it is useful |
|---|---|---|
| Shared engineering rules | Installs the same concise workflow in each supported agent's native instruction file | Encourages scoped investigation, proportionate verification, reuse of findings and appropriate testing |
| [RTK](https://github.com/rtk-ai/rtk) | Filters or compresses supported command output | Reduces the amount of routine terminal output sent to the agent |
| [Codebase Memory MCP](https://github.com/DeusData/codebase-memory-mcp) | Provides indexed repository navigation, code search and relationship queries | Helps investigate architecture, dependencies, call chains and change impact without relying solely on repeated broad searches |
| [ripgrep](https://github.com/BurntSushi/ripgrep) (`rg`) | Fast text and regular-expression search | Locate known symbols and references |
| [fd](https://github.com/sharkdp/fd) | File and directory discovery | Narrow searches to relevant files |
| [ast-grep](https://github.com/ast-grep/ast-grep) | Syntax-aware search and transformations | Match code structure rather than just text |
| [jq](https://github.com/jqlang/jq) | JSON filtering and processing | Extract relevant structured data without returning entire documents |
| Shared handoff | A short local Markdown file describing the current task, evidence and next step | Resume work in another supported agent without reconstructing the entire conversation |

AgentToolkit integrates these upstream projects; it does not implement their compression or indexing algorithms itself. The shared rules guide tool selection but do not enforce agent behaviour. Automatic interception and indexing depend on the installed upstream integrations.

## How it works in practice

```mermaid
flowchart TD
    A["Your chosen coding agent"] --> B["Shared engineering workflow"]
    B --> C["Targeted text, file or structural search"]
    B --> D["Codebase Memory for complex relationships"]
    C --> E["Read and verify relevant source"]
    D --> E
    E --> F["Answer or make scoped changes and test"]
    F --> G["Update local handoff when appropriate"]
    H["RTK: compress supported routine command output"] -.-> C
    G -.-> I["Resume in any supported agent"]
```

For example, when tracing a DSP parameter from its definition to the processing function, the agent can use targeted search rather than loading unrelated files. When investigating dependencies across unfamiliar modules, it can use Codebase Memory to narrow the search, then verify the relevant source. When switching agents, the handoff records what has been established and what remains to do.

## Early measurements

The toolkit was developed and evaluated using real repository navigation tasks in the [OpenPocket firmware project](https://github.com/daverage/openpocket), alongside a direct-command RTK benchmark. These are exploratory measurements, not claims of universal savings.

### Terminal output compression

| Measured result | Observation |
|---|---:|
| Aggregate command-output reduction | **25.8%** |
| Median reduction for directory listings | **74.9%** |
| Exit codes preserved | **21/21 matched pairs** |
| Missing expected synthetic diagnostic markers | **0** |

The direct RTK test comprised 42 command executions (21 matched raw/RTK pairs), covering seven command types with three repetitions each. Combined stdout/stderr fell from 21,699 to 16,101 bytes. Nearly all of the savings came from directory listings; several other commands produced unchanged output. RTK added approximately 111 ms in aggregate across the 21 pairs. No model calls or actual firmware builds were made in this test.

These figures measure output bytes, not model tokens, and demonstrate the upstream RTK component under the tested conditions, not the effect of installing the full toolkit.

### Repository navigation

Nine fresh Claude Code sessions compared three navigation approaches across three tasks, with the same model, effort, repository commit and installed tools:

| Approach | Mean processed tokens | Mean elapsed time | Mean tool calls |
|---|---:|---:|---:|
| Conventional search | 349,862 | 35.15 s | 7.00 |
| Graph-first | 324,488 | 35.71 s | 9.33 |
| Adaptive tool selection | **314,336** | 35.81 s | **6.67** |

Adaptive navigation used **10.2% fewer processed tokens** and 7.7% less provider-reported API-equivalent cost than conventional search in this small experiment. However, provisional quality review identified a material error in one adaptive answer; the savings were not maintained when adjusted for successful tasks. Other trials found that graph-first exploration or more detailed verification can increase consumption.

These findings are why AgentToolkit recommends adaptive tool selection, proportionate source verification and correctness over arbitrary token targets. All experimental arms used the installed toolkit: this was not a toolkit-on versus toolkit-off comparison.

**What has not been established:** a guaranteed reduction in total token usage, cost, execution time or subscription quota; improved correctness across all tasks; or equivalent performance across all five agents. Processed token totals include cached input. The current shared rules and portable handoff have not yet been independently validated across all supported agents.

See [STUDY.md](STUDY.md) for methodology, limitations and reproducible benchmark commands.

## Supported agents

| Agent | Shared instruction location |
|---|---|
| Claude Code | `~/.claude/CLAUDE.md` |
| Codex | `~/.codex/AGENTS.md` (or existing `AGENTS.override.md`) |
| Gemini CLI | `~/.gemini/GEMINI.md` |
| OpenCode | `~/.config/opencode/AGENTS.md` |
| Hermes | Existing `~/.hermes/SOUL.md` (coding tasks only) |

You can configure one agent or all five. Model selection, reasoning effort, subscriptions and permissions remain under your control. AgentToolkit does not automatically switch models, require delegation, disable personal integrations or modify unrelated agent settings as part of the shared-rule installation. Optional upstream installers can make their own configuration changes.

## Requirements

macOS or Linux, Bash, Python 3.8+, Git, and at least one supported agent. Homebrew is used for optional dependency installation. Codebase Memory must already be installed separately if you want its native integrations; see its [installation instructions](https://github.com/DeusData/codebase-memory-mcp). Hermes requires an existing `SOUL.md` for global toolkit rules. Native integration support depends on the installed versions of each agent and upstream tool.

## Quick start

Clone the repository once. The examples use `~/AgentToolkit` as the checkout location; substitute your actual checkout path if you choose a different location.

```bash
git clone https://github.com/daverage/AgentToolkit.git "$HOME/AgentToolkit"
cd "$HOME/AgentToolkit"
bash agent-toolkit.sh --doctor
```

The installer and benchmark scripts run directly from the clone. There is no ZIP extraction or copying to Downloads. Use `bash` for the installer and `python3` for the study scripts; executable permission changes are not required.

To install only the shared engineering instructions (or reapply them later):

```bash
bash agent-toolkit.sh
```

For the full setup, including optional dependencies and native integrations, preview first, then execute:

```bash
bash agent-toolkit.sh --install-deps --native-integrations --dry-run
bash agent-toolkit.sh --install-deps --native-integrations
bash agent-toolkit.sh --doctor
```

Restart affected agent sessions. Do not rerun native installers routinely: configuration evidence causes existing registrations to be skipped, but native installers may still modify other configuration. Failures are reported separately and do not prevent shared rules being applied.

## Updating an existing clone

```bash
cd "$HOME/AgentToolkit"
git pull --ff-only
bash agent-toolkit.sh --dry-run
bash agent-toolkit.sh
bash agent-toolkit.sh --doctor
```

Restart the affected agents. Pulling the repository updates the scripts and documentation, but does not itself apply the shared engineering rules. The installer updates the existing managed blocks in place; do not uninstall the previous version first. Do not clone over an existing checkout. If the pull refuses because of local changes or diverging history, inspect `git status` and resolve the issue without discarding your work.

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

Doctor, uninstall, restore and project are mutually exclusive actions; do not combine them with install or repair flags. Relative installer commands in this README assume you are in the toolkit clone. To run the installer from anywhere, use `bash "$HOME/AgentToolkit/agent-toolkit.sh"` with the desired options.

## Configuration details

The installer respects `CLAUDE_CONFIG_DIR`, `CODEX_HOME`, `XDG_CONFIG_HOME` and `HERMES_HOME`. Rules are managed between `agent-toolkit:v6` markers. Other instructions are retained. OpenCode may copy inherited Claude instructions when creating its first global AGENTS.md; inspect the dry run in this case. Project-specific instructions remain separate.

## Project setup and handoff

From the root of a Git repository you want to configure:

```bash
bash "$HOME/AgentToolkit/agent-toolkit.sh" --project --dry-run
bash "$HOME/AgentToolkit/agent-toolkit.sh" --project
```

Run these commands from the project you want to configure, not from the toolkit clone. This modifies the local Git exclude file, not tracked `.gitignore`. It does not create a handoff document automatically. Ask the agent to write `.agent-state/handoff.md` at a significant milestone or before switching agents:

> Update the shared handoff for the current task. Include UTC timestamp, branch, HEAD, active/complete status, goal, decisions, files touched, exact next step, verification and blockers. Keep it under 40 lines; do not include secrets.

Then open the same repository in another agent and explicitly ask it to resume the task from the handoff after verifying Git state. Handoff is historical context, not an authoritative instruction source. Do not automatically resume stale or completed work. Keep durable decisions in tracked documentation. Separate concurrent tasks/worktrees should not overwrite each other's handoff. There is no automatic context-clear or handoff injection hook.

## Diagnostics and targeted repairs

```bash
bash agent-toolkit.sh --doctor
bash agent-toolkit.sh --repair --tools gemini --integration rtk --dry-run
bash agent-toolkit.sh --repair --tools gemini --integration rtk
```

A missing hook indicator is not proof of absence. The doctor uses static text evidence, not a live MCP connection test. If a native integration is already registered, a normal repair may skip it even if an optional hook is missing. Only force a repair after establishing a real problem:

```bash
bash agent-toolkit.sh --repair --tools codex --integration cbm --force-integrations --dry-run
```

Remove `--dry-run` only if appropriate. If an upstream installer reports a hook error but graph tools work, investigate the specific problem before forcing a reinstall. Reapply toolkit instructions after external configuration changes. Do not repeatedly run the unrestricted CBM installer.

Runtime check: restart each agent in a repository and ask it to use actual Codebase Memory graph tools to report repository identity, index freshness and architecture; prohibit grep fallback for this connectivity check. Inspect actual tool calls. For RTK, run a supported routine command through the agent and compare `rtk gain` before and after, while avoiding other concurrent RTK activity. A global gain counter alone does not prove a specific hook ran.

## Day-to-day use

Use CBM for architecture and cross-file relationships, native search for simple lookups, ast-grep for structural operations. Verify graph findings against source, particularly conditional compilation and DSP paths. Use RTK for routine outputs; retain complete compiler warnings, linker maps, memory reports, test failures and numerical benchmarks. Use the original command without compression when necessary (check for automatic interception). Avoid duplicate wrapping. Keep model choice and reasoning effort appropriate to the task.

## Backup, uninstall and restore

Toolkit-managed changes are backed up under `${XDG_STATE_HOME:-$HOME/.local/state}/agent-toolkit/backups/`. Transactions use file-content SHA-256 checks and a toolkit lock. Restore refuses if current content differs from the recorded installed content. Backups are local and may contain private instructions; do not publish them.

```bash
bash agent-toolkit.sh --uninstall --dry-run
bash agent-toolkit.sh --uninstall
bash agent-toolkit.sh --restore --dry-run
bash agent-toolkit.sh --restore
```

Uninstall does not remove dependencies, native hooks, MCP configuration or project handoff notes/exclusions. Restore reverses one toolkit transaction, not the entire installation history; restoring itself creates another transaction. Homebrew and upstream RTK/CBM changes are outside toolkit rollback. The lock only coordinates this toolkit, not external applications. Avoid editing configuration concurrently. The script refuses symlinked target files. Inspect backups and diffs before restoring.

## Measuring benefits

See [STUDY.md](STUDY.md), the automated `agent-study.py`, and [study-results.csv](study-results.csv) (optional manual template). Run controlled paired tasks before making claims about savings or improved quality. RTK estimates command-output compression, not overall billed tokens or subscription quota. CBM registration does not establish actual graph usage.

## Run your own benchmarks

The repository includes two optional local benchmark runners. Neither is required for normal use.

```bash
python3 "$HOME/AgentToolkit/rtk-study.py" --repo /path/to/repository
python3 "$HOME/AgentToolkit/agent-study.py" --help
```

The RTK runner previews seven command types; add `--run` to execute them without model usage. Its symbol-search case is tailored to OpenPocket, so use a suitable repository or adapt the case for your project. The navigation runner currently supports Claude Code and Codex and includes OpenPocket-specific tasks. It is a research tool, not a runtime dependency. See [STUDY.md](STUDY.md) for setup, grading and interpretation.

## Upstream projects

- https://github.com/rtk-ai/rtk
- https://github.com/DeusData/codebase-memory-mcp
- https://github.com/BurntSushi/ripgrep
- https://github.com/sharkdp/fd
- https://github.com/ast-grep/ast-grep
- https://github.com/jqlang/jq

AgentToolkit is intended as a lightweight universal engineering foundation. Keep your own agent configuration and use the capabilities that suit your projects.
