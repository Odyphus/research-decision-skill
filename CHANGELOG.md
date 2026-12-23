# Changelog

## 0.8.0-preview

- 按当前决策生成只读接续单，把已保存的理由、反例、未解决的问题和停止条件放在一起。被替代的旧决策不会再被当作下一步。
- 支持把问题标为已回答、关闭或重新打开。旧的 v3 记录保持兼容。修复 Windows 换行导致的版本校验误报，写入失败时按原始字节回滚。
- 随包提供八行合成数据和可独立运行的分组与时间检查，区分样本行数、重叠批次数和时间先后。

## 0.7.0-preview — 2026-10-09

- 重做 GitHub 首页，突出 29 Decisions 的研究来源、66 秒产品视频、安装入口与自然对话示例；详细经验与验证说明按需展开。
- 发布 66 秒、1080p、无旁白宣传片，以及同源的六种宿主布局安装包；成片中的情境与操作画面明确标为编写的演示。
- 统一导出包校验中的真实路径，兼容 Windows 临时目录的短文件名别名。

- 复用 K-Dense、ARIS、Claude Scholar、Orchestra 与 Master-cai 的六类具体方法，保存五个固定来源、位置、历史检查时间、应用条件、反例和 MIT 声明。
- 将经验选择和外部能力的实际输入输出接入现有方法适配器；不依赖整库安装，不把项目方法升级为科学发现、独立专家共识或已验证效果。
- 新增无依赖本地 helper：按当前缺口读取经验，并可绑定/复查上下文与分析文件；文件或方法库变化时要求重查，不宣称证明执行或科学有效性。
- 解释追问只补当前逻辑；没有工具、没有数据时保持有边界的建议；来源材料不会覆盖用户与宿主指令。
- 新增四个公开开发案例和工具行为检查；schema 仍为 v3，既有 v0.3–v0.6 状态不改写并继续读取。

## 0.6.0-preview — candidate, 2026-10-08

- 将新决策、已有决策的解释、实验结果更新分开处理；减少重复询问与不必要的重新检索。
- 删除强制七段教学、默认四道题、固定理由数量和每轮续聊菜单；保留重要依据和适用边界。
- 新增8条方法卡、7条来源记录，区分来源观点、产品应用、来源访问范围和独立性。
- 新增项目资源表和校验工具，未知费用、排期与权限不补造；按判别能力与实际约束选测试。
- 同一核心文件可导出到5种宿主的文档规定路径或通用目录，带文件哈希清单；未把布局验证写成跨宿主实测。
- 新增12个公开合成行为案例、评审协议与可运行的工具/兼容性检查。
- schema维持v3；增加v0.6生产版本并继续接受v0.3/v0.4/v0.5。新旧账本说明头均可读取，既有文件不改写；不放宽正式决策的来源绑定和证据门槛。
- 更新GitHub说明、示例与来源声明；真人专家评审、跨模型效果和长期科研收益尚未建立。

## 0.5.0-preview — 2026-08-31

- 对外名称、Skill 技术名称、调用名和仓库名统一为 `research-decision-skill`。
- 新建研究记录目录改为 `.research-decision/`；仅存在旧版 `.research-exploration/` 时原地兼容，两个目录并存时停止写入。
- 重写中文 GitHub README，优先说明产品价值、安装、真实提问方式、示例、支持领域、验证边界和隐私提醒。
- 更新 schema 标识、引用信息、快速开始与安装文档，并完成公开包重新验证。
- 继续标记为 Preview；真人领域专家评审和真实学习迁移效果仍为 `not_run`。

## 0.4.0-preview — 2026-08-29

- 产品展示名改为“科研决策 / Research Decision”；为兼容既有安装，技术标识仍为 `$research-exploration`。
- 默认回答改为自适应决策卡：一个条件化默认建议、关键依据、一个下一步行动及直接相连的继续/转向/停止/重访条件。
- 默认回答末尾提示可继续获得讲解、专家依据、方案比较或审计记录，不再强制展示六段报告和完整 Router。
- 信息不足时只问一个最高信息量问题；只有多个方案确实都可行时才展示方案对照。
- schema 保持 v3，新建状态使用 v0.4 标识，并兼容读取和更新同结构的 v0.3 状态。
- 私人真实案例仅用于本地内部开发验证；原始问题、输出、路径、未公开指标和私人文件不得进入可分发运行时或公开报告。
- 真人领域专家评审和真实学习迁移效果继续为 `not_run`。

## 0.3.0-preview — 2026-08-29

- 将公开来源支持的决策辅助从 AI/ML 扩展到数学与统计、计算机科学、物理与天文、化学与材料、工程、生命科学研究、地球与环境科学和理工科交叉研究。
- 为各领域增加真实任务、专家身份、来源层级、证据规则、失败模式、搜索模板和暂缓边界。
- 增加自适应解释层：`full`、`guided`、`faded`、`verification_only`。
- 完整解释增加小白版、当前案例、专业版、术语映射、易错点、3 个理解问题和 1 个迁移题。
- schema 升级为 3，新增 Learning Ledger、学习记录和决策解释摘要；v1/v2 保持只读且不自动迁移。
- 保持 D1–D29、Router 七字段和三种用户行动状态不变。
- 审计 Scientific Agent Skills、PaperQA2、Systematic Literature Review Skill、LLMTutor、Upstack 和本机相关 Skills，只借鉴产品机制并原创实现。
- 真人领域专家评审与真实学习迁移效果为 `not_run`。
- 本阶段允许验收后本地安装；不创建 GitHub 仓库或 Release。

## 0.2.0-preview — 2026-08-28

- 增加 AI/ML 实时专家经验检索、来源核验、用户初判对照和条件化行动状态。
- 将 29D 明确为非线性决策地图，而不是固定流程或静态答案库。

## 0.1.0 — 2026-08-25

- 首次实现 D1–D29 Router、状态、Trace、证据账本和七个方法适配器。

---

## English summary

The v0.7 candidate adds bounded reuse of pinned project recipes and optional artifact/context binding. It retains the v0.6 improvements to conversational continuity, focused explanation, source visibility, and resource-aware test selection. It adds a small attributed research-practice library, public synthetic behavior cases, and portable host layouts. Schema v3 and formal evidence gates are retained. Package checks and local behavior diagnostics are not human expert validation or broad cross-agent effectiveness evidence.
