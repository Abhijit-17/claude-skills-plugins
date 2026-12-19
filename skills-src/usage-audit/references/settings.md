# Setting names (checked in the docs on 2026-12-19)

Written in ASD-STE100. If a name is not in this table, or the date is more than 3 months old, check it in https://code.claude.com/docs/en/settings-reference before you propose it.

| Name | Where | Values | Use | Doc page |
|---|---|---|---|---|
| `model` | settings file | alias or model ID | the model of new sessions | settings-reference |
| `effortLevel` | settings file | `low`, `medium`, `high`, `xhigh` | default effort | settings-reference |
| `maxEffortLevel` | settings file | `low` to `max` (`max` = no cap) | cap on effort; the lowest cap wins | settings-reference |
| `autoCompactWindow` | settings file | 100000 or more, or `"auto"` | how full the context gets before auto-compact | settings-reference |
| `autoCompactEnabled` | settings file | true, false | turns auto-compact on or off | settings-reference |
| `idleCompaction` | settings file | false turns it off (v2.1.290 or later) | stops compaction of an idle long chat | prompt-caching |
| `promptCacheTtl` | settings file | `5m`, `1h` | cache lifetime of the main chat (default 1h on a subscription inside the plan) | prompt-caching |
| `subagentPromptCacheTtl` | settings file | `5m`, `1h` | cache lifetime of sub-agents, workflows and background requests (default 5m) | prompt-caching |
| `CLAUDE_CODE_SUBAGENT_MODEL` | `env` in a settings file | alias or model ID | model of sub-agents that set no model (not Explore and Plan by itself) | sub-agents |
| `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` | `env` in a settings file | `1` | every sub-agent, teammate and workflow agent on that model (v2.1.257 or later) | sub-agents |
| `CLAUDE_CODE_EXPERIMENTAL_CODE_MODE` | shell or `env` in the user settings (project settings are ignored) | `1` on, `0` off (a `0` anywhere wins) | Code Mode, experimental (v2.1.323 or later) | code-mode |
| `CLAUDE_CODE_GOAL_CHECKIN_MINUTES` | env | `0` turns idle goal check-ins off | goals | costs |
| `crossSessionInbound` | settings file | `accept`, `hold`, `refuse` | `hold` stops idle turns from other sessions' messages | costs |
| `skillOverrides` | settings file | per skill: `on`, `name-only`, `user-invocable-only`, `off` | hide or shorten a skill in the listing | skills |
| `disableBundledSkills` | settings file | true | turns off the skills and workflows that come with Claude Code | settings-reference |
| `disableWorkflows` | settings file | true | turns off dynamic workflows | settings-reference |
| `disableRemoteControl` | settings file | true | turns off Remote Control | settings-reference |
| `disableClaudeAiConnectors` | settings file | true | turns off claude.ai connectors in Claude Code | settings-reference |
| `enableArtifact` | settings file | false | turns off the Artifact tool (`disableArtifact` is deprecated) | settings |

Prices for `usage_report.py` (list price, platform.claude.com/docs/en/about-claude/pricing, 2026-12-19), per million tokens, input and output: Fable 5.2 $8 and $40; Opus 5.5 $4 and $20; Sonnet 5.5 $2 and $10; Haiku 5.5 $0.10 and $0.50 (prompts up to 100,000 tokens). Cache write: 1.25 times input (5 minutes), 2 times input (1 hour). Cache read: 0.025 times input (Fable 5.2), 0.05 (Opus 5.5, Sonnet 5.5), 0.1 (other models). On a subscription these dollars are not a bill; they only rank the causes.
