# 个人项目开发流程 Skill

这是一个用于个人项目 0-1 开发、长期迭代、测试验收、发布和文档治理的 Skill。

当前版本：1.6.0　最近更新：2026-12-30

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
| 建立 AI 记忆库 | `assets/templates/12_记忆库使用说明.md` |
| 创建记忆库入口 | `assets/templates/13_记忆库入口模板.md` |
| 验收和发布 | `assets/templates/06_验收与发布模板.md` |
| 编写运行手册 | `assets/templates/07_运维手册模板.md` |
| 判断文档放置位置 | `assets/templates/08_文档管理与SSOT规范.md` |
| 管理进度和版本 | `assets/templates/09_进度与变更日志模板.md` |
| 建立结构检查（可选） | `assets/templates/15_文档结构检查脚本.py` |

日常提问、授权、测试、dry-run、验收和发布话术见 `日常使用速查.md`。

按需参考文档位于 `assets/references/`，由 AI 在对应模式下读取，不复制到项目：方案澄清与领域建模、疑难 Bug 诊断、测试设计与双轴评审、架构设计与深化。

## 1.6.0 的主要变化

- **架构设计与深化**：新增 `assets/references/架构设计与深化.md`，引入深模块、接口、深度、接缝、适配器、杠杆、局部性、删除测试、设计两次和只读架构巡检；`03` 新增 §14 模块深度与接缝自检，`05 §3.1` 增加模块深度与接缝检查；巡检候选写入 `records/evidence/architecture-review-*.md`，不直接重构，需经用户选择后再走 CHG。
- **自动化维护**：新增 `scripts/verify_skill_release.py`，默认只读校验与具体 harness 无关的核心发布内容（frontmatter、版本一致性、`zcode-package` 与 zip 快照）；可选通过 `--harness-config` 校验已配置的 harness 安装副本、启用状态与市场源，不在核心脚本中写死任何 harness 或本机路径。
- **模板与提示词**：`03`、`05`、`08`、`10`、`日常使用速查.md`、`目录导航.md`、`assets/README.md`、`assets/templates/README.md`、`agents/openai.yaml` 同步架构参考与校验工具入口；检查脚本模板版本升至 1.6.0。

## 1.5.0 的主要变化

- **简洁优先**：`01` §1 新增第 16 条；`05` §3.1 新增最简可行方案、不能更简单的原因、未要求的抽象/配置/错误处理等自检；代码任务坚持最少且充分的实现。
- **精准修改**：`01` §1 新增第 17 条；`11` 执行规则 3 与《测试设计与双轴评审》细化“不顺手改相邻代码/注释/格式、匹配现有风格、只清理本次产生的孤儿代码、既有死代码只报告、每行修改可追溯”。
- **主动呈现假设与更简单方案**：《方案澄清与领域建模》新增编码前四问；澄清提示词要求主动说明多种解释、更简单方案或反对意见，不静默选择、不迎合过度设计。
- **评审与提示词补强**：`05 §10.2` 规范与设计轴重点检查过度设计、无关修改、顺手重构与风格漂移；`测试设计与双轴评审.md` 新增“简洁优先与精准修改”章节及正反例；`日常使用速查.md` 增加 L1 三行轻量计划；`agents/openai.yaml` 默认提示词同步补强。
- **检查脚本**：模板版本升至 1.5.0；不新增模板文件。

## 1.4.0 的主要变化

- **方案前澄清**：从“一次只问一个”升级为设计树与前沿轮次（方案编制阶段每轮只问无前置依赖的决策，默认 3–5 个，逐题给推荐答案）；事实由 AI 查证，取舍由用户决定；实施阻塞仍保持单问聚焦（`SKILL.md`「沟通与澄清」）。
- **领域术语与 ADR 门槛**：新增 `16_领域术语表模板.md`（落地 `docs/glossary.md`，懒创建）；ADR 只在难以逆转、缺少背景会困惑、存在真实取舍三项同时满足时创建（`04` §0）。
- **按需参考文档**：新增 `assets/references/方案澄清与领域建模.md`、`疑难Bug诊断.md`、`测试设计与双轴评审.md`，控制主 Skill 上下文体积。
- **疑难 Bug 诊断闭环**：先建立能对当前症状变红的紧反馈回路，再复现、最小化、提出 3–5 个可证伪假设、单变量插桩、修复并补回归测试；无法复现时停止并请求证据。
- **测试接缝与双轴评审**：`05` 新增 §6.4 测试接缝与质量检查、§10.2 实现后双轴评审（方案符合 / 规范与设计）；`06` 就绪判定增加双轴评审阻塞项关闭；`01` §1 新增第 14、15 条，`08`/`09`/`10`/`11`/`12`/`14` 同步术语、澄清与验证规则。
- **检查脚本**：模板版本升至 1.4.0；`docs/glossary.md` 作为可选文档缺失时仅提示。

## 目录含义

Skill 自身的目录划分与各目录用途、项目推荐的目录结构，以及 `plans`/`active`/`archive` 的区分，均见 `目录导航.md`。

## AI 记忆库与单步骤开发

长期使用 AI 助手的项目可以启用项目根目录下的 `memory-bank/`。它始终只是 AI 上下文层，只保存摘要、当前实施计划、进度索引和正式文档链接；权威关系的唯一定义处是 `assets/templates/01_项目规则模板.md` §2（落地为项目 `PROJECT_RULES.md` §2）。具体规则和提示词见 `assets/templates/12_记忆库使用说明.md`。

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
