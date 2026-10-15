# 个人项目开发流程 Skill

这是一个用于个人项目 0-1 开发、长期迭代、测试验收、发布和文档治理的 Skill。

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
| 明确项目目标 | `assets/templates/02_项目章程与需求模板.md` |
| 设计系统结构 | `assets/templates/03_架构与技术栈模板.md` |
| 记录技术选型 | `assets/templates/04_ADR技术决策模板.md` |
| 规划功能或修复 | `assets/templates/05_功能变更方案模板.md` |
| 拆分 AI 实施步骤 | `assets/templates/11_实施计划模板.md` |
| 建立 AI 记忆库 | `assets/templates/12_记忆库使用说明.md` |
| 创建记忆库入口 | `assets/templates/13_记忆库入口模板.md` |
| 验收和发布 | `assets/templates/06_验收与发布模板.md` |
| 编写运行手册 | `assets/templates/07_运维手册模板.md` |
| 判断文档放置位置 | `assets/templates/08_文档管理与SSOT规范.md` |
| 管理进度和版本 | `assets/templates/09_进度与变更日志模板.md` |

日常提问、授权、测试、dry-run、验收和发布话术见 `日常使用速查.md`。

## 目录含义

| 目录 | 中文含义 |
|---|---|
| `agents` | Codex 的界面元数据；TRAE/CodeBuddy 通常可忽略 |
| `references` | Skill 执行时按需阅读的参考流程 |
| `assets` | Skill 使用的资源文件 |
| `assets/templates` | 可复制到项目中的中文模板 |

项目中的方案目录推荐使用：

```text
docs/plans/active/     # 进行中的方案
docs/plans/archive/    # 已完成、暂停或废弃的方案
```

这里的 `plans` 表示文件类型，`active` 和 `archive` 表示生命周期状态。

## AI 记忆库与单步骤开发

长期使用 AI 助手的项目可以启用项目根目录下的 `memory-bank/`。它始终只是 AI 上下文层：`docs/` 与 `records/` 是正式文档唯一真相源，记忆库只保存摘要、当前实施计划、进度索引和正式文档链接。具体规则和提示词见 `assets/templates/12_记忆库使用说明.md`。

实施计划使用 `assets/templates/11_实施计划模板.md`：每一步都要有允许修改范围、验证方式、完成标准和停止条件。当前步骤未验证通过或未得到继续授权时，AI 不进入下一步。

`CHG-*.md` 负责正式变更方案、授权、风险、验收和回滚；实施计划只能拆解已批准 CHG 的实施批次。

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

`assets/templates/` 是模板的唯一实体位置，不存在需要同步的第二份副本，修改模板只改这里。`assets/templates/README.md` 是面向复制后项目的模板包说明，与 Skill 根目录 `README.md` 的使用入口职责不同，不要求逐字一致。

