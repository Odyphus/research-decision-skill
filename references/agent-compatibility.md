# Agent compatibility

One canonical Skill folder, with relative references and optional Python helpers, is used across hosts. The core does not call a vendor-specific tool name. `agents/openai.yaml` is optional Codex UI metadata, not a runtime dependency.

## Capability levels

| Available capability | Behavior |
| --- | --- |
| Conversation only | Discuss the supplied evidence, explain methods, maintain context within this chat; no file or cross-chat memory claims |
| File/reference access | Read the selected domain and practice cards; use supplied project/resource records |
| Browser/search | Verify current or uncertain claims and inspect original source passages |
| Python 3.10+ and authorized writes | Use the optional strict v3 state writer and resource validator |

Tools, network, and write permissions come from the host and user, not this Skill. A model name such as DeepSeek is not a host capability contract. Unknown wrappers require a capability check rather than a guessed installation command.

## Documented project locations

Official documentation checked 2026-10-08. These are documentation-backed discovery paths; they are not five completed host behavior tests. Copy the entire `research-decision-skill` directory, not only `SKILL.md`.

| Host | Project directory containing the Skill | Official source |
| --- | --- | --- |
| Codex | `.agents/skills/research-decision-skill/` | [Build skills, Where Codex loads local skills](https://learn.chatgpt.com/docs/build-skills) |
| Claude Code | `.claude/skills/research-decision-skill/` | [Extend Claude with skills](https://code.claude.com/docs/en/skills) |
| GitHub Copilot | `.github/skills/research-decision-skill/` | [Adding agent skills](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills) |
| Cursor | `.cursor/skills/research-decision-skill/` | [Agent Skills](https://cursor.com/docs/skills) |
| Gemini CLI | `.gemini/skills/research-decision-skill/` | [Agent Skills](https://geminicli.com/docs/cli/skills/) |

Codex, Copilot, Cursor, and Gemini also document `.agents/skills` discovery in relevant scopes. Use one active copy per host; do not scatter copies with the same skill name. User/global, remote, cloud, and workspace-trust behavior differs by host; consult the linked documentation rather than assuming local installation synchronizes everywhere.

## Build a portable package

```text
python scripts/build_portable.py --target codex --output /path/to/new-export
python scripts/build_portable.py --target claude-code --output /path/to/another-export
```

Targets: `codex`, `claude-code`, `copilot`, `cursor`, `gemini-cli`, `generic`. The builder creates a new export directory with the correct project-relative layout, the same core bytes, a file hash manifest, and instructions. It never writes to installed Skill directories or overwrites an existing destination. Copying into a host and testing discovery are separate steps.

For a plain chat app with no Skill-file support, use [conversation-starter.md](../templates/conversation-starter.md). It is a reduced workflow prompt, not an equivalent installation: the full domain packs, source library, scripts, and automatic triggering are unavailable unless explicitly supplied. No unsupported host should be labeled “fully compatible.”

## Verification ladder

Report separately: format/link validation; package layout and byte identity; host discovers the skill; host invokes it with references/tools; and useful research behavior. Structural success does not prove scientific quality or cross-model performance. See [evaluation guide](../evals/README.md).
