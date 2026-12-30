# 个人项目开发流程 Skill

这是一个用于个人项目 0-1 开发、长期迭代、测试验收、发布和文档治理的 Skill。

当前版本：1.7.0　最近更新：2026-12-30

## 第一次使用

请先阅读：

1. 本文件；
2. `目录导航.md`；
3. `日常使用速查.md`；
4. `assets/templates/README.md`。

然后根据任务选择模板：

| 你的任务 | 先看什么 |
|---|---|
| 初始化新项目 | `assets/templates/10_项目初始化检查清单.md` |
| 维护项目级规则 | `assets/templates/01_项目规则模板.md` |
| 明确项目目标 | `assets/templates/02_项目章程与需求模板.md` |
| 设计系统结构 | `assets/templates/03_架构与技术栈模板.md` |
| 设计模块接口或做架构巡检 | `assets/references/架构设计与深化.md` |
| 定义业务口径与不变量 | `assets/templates/14_业务口径与不变量模板.md` |
| 统一领域术语 | `assets/templates/16_领域术语表模板.md` |
| 记录技术选型 | `assets/templates/04_ADR技术决策模板.md` |
| 规划功能或修复 | `assets/templates/05_功能变更方案模板.md` |
| 拆分 AI 实施步骤 | `assets/templates/11_实施计划模板.md` |
| 建立 AI 记忆库（默认不启用） | `assets/templates/12_记忆库使用说明.md` |
| 创建记忆库入口 | `assets/templates/13_记忆库入口模板.md` |
| 验收和发布 | `assets/templates/06_验收与发布模板.md` |
| 编写运行手册 | `assets/templates/07_运维手册模板.md` |
| 判断文档放置位置与防膨胀 | `assets/templates/08_文档管理与SSOT规范.md` |
| 管理进度和版本 | `assets/templates/09_进度与变更日志模板.md` |
| 会话交接、阶段复盘或大型主题地图 | `assets/references/会话交接与阶段复盘.md` |
| 建立结构检查（可选） | `assets/templates/15_文档结构检查脚本.py` |

日常提问、授权、测试、dry-run、验收和发布话术见 `日常使用速查.md`。

按需参考文档位于 `assets/references/`，由 AI 在对应模式下读取，不复制到项目：方案澄清与领域建模、疑难 Bug 诊断、测试设计与双轴评审、架构设计与深化、会话交接与阶段复盘。

## 1.7.0 的主要变化

- **文档防膨胀与上下文保鲜**：`09` §A 将 `records/progress.md` 重构为常量大小控制台（降序滚动保留最近 10–15 条索引，超出默认移出，历史以归档 CHG/Git/CHANGELOG 为准，也支持按季/月归档至 `records/archive/`）；`08` §6、`03` §8、`06` 明确现状快照型文档覆写更新、禁止按方案编号追加历史流水；`01` §7 补充常驻规则精简与自动化优先纪律；`01` §5 与 `03` §11/§12 补充临时探针/调试服务与生产数据目录隔离。
- **反转 `memory-bank/` 默认推荐**：`10`、`12`、`13`、`SKILL.md` 明确 `memory-bank/` 默认不启用，优先保持正式文档精炼；启用时 `memory-bank/progress.md` 仅服务当前 CHG 并在归档后重置，且摘要体量不得超过正式文档。
- **会话交接、复盘与可选主题地图**：新增 `assets/references/会话交接与阶段复盘.md` 及 `SKILL.md` 工作模式 13，规范不污染仓库的临时交接摘要、自动化优先的只读复盘与可选跨多 CHG 的 `MAP-*.md` 纯索引地图。
- **检查脚本与一致性修复**：`15_文档结构检查脚本.py` 升至 `1.7.0`，修复 `CLAUDE.md`/`AGENTS.md` 替代 `PROJECT_RULES.md` 时误报缺失的 Bug，并新增进度/规则/记忆库/架构体量软告警与活跃文档本地死链检查；`SKILL.md` frontmatter、`agents/openai.yaml` 与 `08` §8 同步瘦身和对齐。

更早版本的完整变更记录见 `CHANGELOG.md`。

## 目录含义

Skill 自身的目录划分与各目录用途、项目推荐的目录结构，以及 `plans`/`active`/`archive` 的区分，均见 `目录导航.md`。

## AI 记忆库与单步骤开发

`memory-bank/` **默认不启用**。新项目和正式文档保持精炼的项目，优先直接按需读取 `docs/`、`records/` 和 `docs/plans/active/IMP-*.md`。仅当正式文档天然庞大、直接按需读取成本过高时，再按 `assets/templates/12_记忆库使用说明.md` 启用项目根目录下的 `memory-bank/`。它始终只是 AI 上下文层，只保存摘要、当前实施计划和正式文档链接，且不得膨胀超过正式文档；权威关系的唯一定义处是 `assets/templates/01_项目规则模板.md` §2（落地为项目 `PROJECT_RULES.md` §2）。

实施计划使用 `assets/templates/11_实施计划模板.md`：每一步都要有允许修改范围、验证方式、完成标准和停止条件。当前步骤未验证通过或未得到继续授权时，AI 不进入下一步。

`CHG-*.md` 与实施计划的关系及其优先级，见 `assets/templates/05_功能变更方案模板.md` 前言；风险等级 L1–L4 的定义处是 `assets/templates/01_项目规则模板.md` §4.1。

`/init`、`/clear`、`/new`、Ask、Plan 等属于具体工具的功能，不是本 Skill 的固定命令。使用时应根据当前客户端提供的等价能力执行，不能把某个工具的命令当成所有工具都支持的前提。

## 常用调用方式

```text
请先进入新手引导模式，用中文解释当前 Skill 的目录和模板用途。
```

```text
请按个人项目流程为“XXX”创建功能变更方案，只读分析，不改代码。
```

```text
批准实施该方案，先执行批次 1，完成后汇报测试结果。
```

```text
请完成验收、进度、CHANGELOG 和相关文档同步。
```

## 维护关系

Skill 自身的版本变更记录见 `CHANGELOG.md`。

`assets/templates/` 是 Skill 内部项目模板的唯一实体位置，修改模板只改这里；`assets/references/` 是 AI 按需读取的纪律参考，不复制到项目；`scripts/verify_skill_release.py` 是维护者使用的发布与安装一致性校验脚本；`scripts/check_privacy.py` 是提交前隐私扫描脚本。`zcode-package/` 与 `personal-project-development.zip` 是发布快照，随版本整体同步。`assets/templates/README.md` 是面向复制后项目的模板包说明，与 Skill 根目录 `README.md` 的使用入口职责不同，不要求逐字一致。

### 维护者校验命令

```bash
python scripts/verify_skill_release.py
python scripts/verify_skill_release.py --json
python scripts/verify_skill_release.py --harness-config /path/to/harness-targets.json
python scripts/check_privacy.py
python scripts/check_privacy.py --history
python scripts/check_privacy.py --denylist /path/to/private-terms.txt
```

默认不读取任何本地 harness 目录。需要检查本机安装副本时，使用通用 JSON 配置描述 `harnesses`（字段与示例见脚本文件头注释），由配置决定检查哪些 harness、路径、启用状态或市场源。

隐私扫描默认检查当前 Git 跟踪文件中的本机绝对路径、邮箱、密钥样式等；`--history` 额外检查提交说明和标签注释；`--denylist` 可指定不随仓库提交的本地敏感词列表。
