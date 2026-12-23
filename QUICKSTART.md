# 快速开始

选择宿主里的 `research-decision-skill`。不需要知道 D 编号，也不必把信息填成固定表格。

## 第一次讨论

```text
我想研究……，已经做过……，得到的结果是……。
我现在犹豫的是……，可用时间和资源是……。
帮我判断下一步，并说明依据为什么适用于这里。
```

不完整的信息也可以开始；Skill 应先读已有上下文，只追问真正会改变选择的缺口。

## 继续一轮实验

```text
按上次的计划做了，结果是……。
这些结果改变了哪部分判断？下一步还需要区分什么？
```

## 接着上次的研究继续

把新结果和打算解决的问题放在一起说。

```text
上次你建议按批次留出测试。现在我核对了拆分，测试日期都更晚，
但有两个批次也出现在训练集。我要判断能否换批使用。
保留还成立的结论，指出哪条证据变了，以及下一步先查什么。
```

[用八行数据复现这个问题](examples/good/held-out-batches.md)。如果已保存项目记录，下面的命令会检查六份文件，并把上次的选择、反对证据、待解问题和改判条件列在一起。它只读本地记录，不替你作决定。

```sh
python -X utf8 scripts/research_state.py resume <project-root>
python -X utf8 scripts/research_state.py resume <project-root> --format json
```

在 Skill 目录运行，把 `<project-root>` 换成研究项目路径。没有保存记录时，直接贴上次的结论与这次的变化即可。要把已解决的问题移出待办或重新打开它，请看[状态操作](references/research-state.md#return-to-a-project)。

## 没听懂其中一句

```text
我不懂“这个结果还不能排除另一种解释”。
用我这次实验的变量和结果，把中间的逻辑补清楚。
```

## 结合校内条件选方法

```text
这些是我能使用的设备/计算资源：……。
已知价格和预约时间是……，不知道的项目先别猜。
哪些方法能区分目前的两个解释？先选一个本周能做、结果有用的测试。
```

可以提供普通表格，也可以使用[结构化资源模板](templates/lab-resources.example.json)。模板里的内容只是示意。

## 需要深入依据或教学

```text
请展开这条建议的来源：原文的具体位置、适用条件，以及哪些是你自己的推断。
```

想系统学习或练习时再提出；回答不默认包含术语对照表、理解题或迁移题。

## 可选项目记录

需要长期记录、且项目可写时，用工具初始化并验证；普通追问无需初始化：

```text
python -X utf8 <skill-root>/scripts/research_state.py init <project-root> --domain engineering --support-status public_source_decision_support_preview
python -X utf8 <skill-root>/scripts/research_state.py validate <project-root>
```

无文件能力时，只能在当前对话延续，或由用户把简短交接摘要带到新对话。

## 复用相关方法

可以直接说：“请用已有研究方法帮我检查这次比较，先看重复是否独立，再说明结果支持到哪一步。”

Skill 会按当前缺口选择[经验卡](references/reused-experience.md)，把方法用于已提供的结果；具体分析只使用当前可用的能力。没有原始数据时，不会把建议写成已完成的统计检验。追问上一句的含义时，沿用同一依据补足解释，不重新启动研究流程。

有 Python 时，可选地查看某一类经验：

```text
python scripts/experience_reuse.py select --task scope-claims
```

这会读取包内已有的固定来源摘要，不进行实时检索，也不要求安装上游项目。原始输入和分析输出的绑定检查见[使用说明](references/reused-experience.md)。
