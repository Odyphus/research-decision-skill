# 安装与升级

当前发布版是 `v0.8.0-preview`。技术名称为 `research-decision-skill`。从[版本页面](https://github.com/Odyphus/research-decision-skill/releases/tag/v0.8.0-preview)下载对应宿主的 ZIP，或检出对应标签；复制整个 Skill 目录，保留 `references/`、`schemas/`、`templates/` 和 `scripts/`。

## 按宿主安装

[适配说明](references/agent-compatibility.md)给出了已核对官方文档的项目路径。只保留一份对该宿主生效的同名 Skill。不要覆盖已有研究记录或把另一版本的资源文件混进来。

以 Codex 项目级安装为例，在目标研究项目中运行：

```powershell
git clone --branch v0.8.0-preview https://github.com/Odyphus/research-decision-skill.git .agents/skills/research-decision-skill
```

该命令固定到本次发布版本。需要跟进开发分支时可省略 `--branch v0.8.0-preview`。ZIP 安装时，将其中完整的 `research-decision-skill` 文件夹放到相应位置；各宿主包里的 `START-HERE.md` 提供说明。

Claude Code 使用 `.claude/skills/`；Copilot 使用 `.github/skills/`；Cursor 使用 `.cursor/skills/`；Gemini CLI 使用 `.gemini/skills/`。宿主本身必须支持 Agent Skills，并具备读取所用参考文件的能力。不要据模型名称推断安装路径。

## 导出对应项目布局

在本仓库中运行，输出到一个尚不存在且位于仓库外的目录：

```text
python scripts/build_portable.py --target codex --output ../research-decision-codex
python scripts/build_portable.py --target claude-code --output ../research-decision-claude
```

其他目标：`copilot`、`cursor`、`gemini-cli`、`generic`。输出包含目录布局、逐文件 SHA-256 清单和放置说明。导出不安装、不修改全局配置、不覆盖目标目录；导出成功也不代表宿主已经识别或执行。

## 验证安装

按宿主文档刷新 Skill 列表或开启新对话，在选择器中确认 `research-decision-skill` 可见。Codex 可显式使用 `$research-decision-skill`；Claude Code 可使用 `/research-decision-skill`；其他宿主按其调用方式选择。

运行一个[合成案例](evals/cases.jsonl)，检查实际回答是否读到了所需资料、保留上下文、说明依据。再运行一次“解释上一句”的追问，观察是否接着回答。宿主的自动选择会受到版本与配置影响，不保证仅写名称就一定加载。

## 能力与降级

- 只讨论已提供的事实与方法，不必有 Python。
- 当前资料检索需要宿主提供浏览或学术搜索；不可用时说明局限，仍可做有条件的分析和测试规划。
- 持久化六类项目记录需要 Python 3.10+ 和授权的项目写入能力。
- 普通聊天应用可用[精简入口](templates/conversation-starter.md)，需要自己提供材料，不能自动加载完整资料库或跨对话记忆。

## 升级与卸载

保留旧 Skill 副本，换入完整的新版本后检查发现与调用。避免让旧名 `research-exploration` 和新名重复触发。v0.8 写入 schema v3，并继续接受 v0.3/v0.4/v0.5/v0.6/v0.7 的同结构状态，不改写其生产版本。

项目只存在 `.research-exploration/` 时继续原地使用；两个状态目录并存时停止写入。schema v1/v2 只读，不自动迁移。卸载 Skill 不会自动删除研究项目记录。
