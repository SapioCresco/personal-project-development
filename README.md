# 个人项目开发流程 Skill

这是一个用于个人项目 0-1 开发、长期迭代、测试验收、发布和文档治理的 Skill。

当前版本：1.3.0　最近更新：2026-12-27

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
| 定义业务口径与不变量 | `assets/templates/14_业务口径与不变量模板.md` |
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

## 1.3.0 的主要变化

- 输入与权限边界、可验证性边界、中断恢复与工作区保护写入 `PROJECT_RULES.md` 模板（§3.1 / §4.2 / §6.1）。
- 授权记录增加授权范围、规则版本、授权时间与重校验条件（`05` §11）；流程阶段新增「待验收」，方案状态新增「待收口」。
- 验收增加就绪判定与门禁结论（`06` §2.3 / §4）、可选的回归防护清单（`06` §7）。
- 进度文档新增「需要你决定」、流程模板版本、挂起原因与恢复条件（`09` §A）；检查脚本增加状态一致性与模板版本提示。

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

`assets/templates/` 是 Skill 内部模板的唯一实体位置，修改模板只改这里；`zcode-package/` 与 `personal-project-development.zip` 是发布快照，随版本整体同步。`assets/templates/README.md` 是面向复制后项目的模板包说明，与 Skill 根目录 `README.md` 的使用入口职责不同，不要求逐字一致。
