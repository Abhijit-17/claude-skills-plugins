# Setting names (checked in the docs on 2026-12-19)

Written in ASD-STE100. If a name is not in this table, or the date is more than 3 months old, check it in https://code.claude.com/docs/en/settings-reference before you propose it.

| Name | Where | Values | Use | Doc page |
|---|---|---|---|---|
| `permissions.defaultMode` | settings file | `default`, `acceptEdits`, `plan`, `auto`, `dontAsk`, `bypassPermissions` | mode of new sessions | permissions, permission-modes |
| `permissions.disableBypassPermissionsMode` | settings file | `"disable"` | nobody can enter bypass mode | settings-reference |
| `permissions.denyInsteadOfPrompting` | user or managed settings | true | a call that would prompt is denied; an unattended run continues | permissions |
| `permissions.deny` | settings file | for example `Read(./.env)`, `Bash(rm *)` | block tool uses; Read and Edit rules use gitignore patterns and also apply to `cat`, `head`, `tail`, `sed`, `tee` in Bash commands that Claude Code can analyze | permissions |
| `enableAllProjectMcpServers` | settings file | true, false | true approves every server in `.mcp.json` with no prompt | settings-reference |
| `sandbox.enabled` | settings file | true | Bash sandboxing on macOS, Linux and WSL2 | settings-reference |
| `sandbox.network.allowedDomains` | settings file | list of hosts | hosts that sandboxed commands can reach | settings-reference |
| `sandbox.network.deniedDomains` | settings file | list of hosts | hosts that are always blocked | settings-reference |
| `sandbox.network.strictAllowlist` | user or managed settings | true | deny hosts outside the list instead of a prompt | settings-reference |
| `cleanupPeriodDays` | settings file | number of days | how long transcripts stay before deletion | settings-reference |
| `disableAllHooks` | settings file | true | turns off all hooks | settings-reference |
| `allowManagedHooksOnly` | managed settings | true | only the organization's hooks run | settings-reference |
| hook `onFailure` | a hook entry | `"block"` | the hook fails closed on an error or a timeout (v2.1.295 or later); without it, a hook error or timeout lets the action continue | hooks |

Hook facts (hooks page): a `PreToolUse` hook blocks a tool call with exit code 2, and its stderr is the reason; or with `hookSpecificOutput.permissionDecision` = `"deny"` and exit 0. Any other exit code is a non-blocking error. Hooks live in `~/.claude/settings.json`, `.claude/settings.json`, `.claude/settings.local.json`, managed settings, plugin `hooks/hooks.json`, and skill and sub-agent frontmatter.

"Yes, and don't ask again" for a Bash command or a WebFetch domain saves the rule to `.claude/settings.local.json` at the root of the git repository (permissions page).
