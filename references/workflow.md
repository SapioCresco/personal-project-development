# 个人项目 Skill 工作流程

## 第一次使用

先向用户用中文解释目录结构，再判断当前任务属于初始化、方案、决策、文档审查、验收还是发布。解释阶段不修改项目文件，除非用户明确要求初始化。

## 推荐项目结构

```text
项目根目录/
├─ PROJECT_RULES.md
├─ docs/
│  ├─ requirements.md
│  ├─ architecture.md
│  ├─ tech-stack.md
│  ├─ plans/active/
│  ├─ plans/archive/
│  ├─ decisions/
│  ├─ contracts/
│  ├─ acceptance.md
│  └─ operations.md
└─ records/
   ├─ progress.md
   ├─ CHANGELOG.md
   └─ evidence/
```

长期使用 AI 助手的项目可在根目录增加可选的上下文层：

```text
memory-bank/
├─ README.md
├─ project-requirements.md
├─ tech-stack.md
├─ architecture.md
├─ implementation-plan.md
└─ progress.md
```

`memory-bank/` 不取代 `docs/` 和 `records/`。无论项目大小，正式需求、架构、技术栈、验收、运维和进度都以 `docs/`、`records/` 为唯一真相源；记忆库只保存摘要、当前计划、进度索引和链接。

## 变更编号

```text
CHG-YYYYMMDD-NNN-short-name.md
```

功能变更和实施计划的状态统一为：`草案 / 待批准 / 实施中 / 待验收 / 已完成 / 已暂停 / 已废弃`。ADR 使用独立的决策状态。

## 个人项目授权边界

个人项目不需要负责人或协作角色字段，但以下操作仍需在执行前明确：

- 生产数据写入、删除、迁移；
- 外部服务真实调用或通知；
- 发布、部署、版本升级；
- 不可逆的批量处理。

只读分析、dry-run、POC、测试和文档编制可以先行。

## CHG 与 IMP 的关系

`CHG-*.md` 是正式变更方案，负责范围、影响、授权、风险、验收和回滚。`implementation-plan.md` 只能拆解已批准 CHG 的实施批次，并在每个步骤中回指 CHG 和批次编号。

## AI 计划与步骤门禁

实施计划应只写清晰、具体的执行指令，不直接写实现代码。每一步都要包含：

- 目标和输入；
- 允许修改范围；
- 验证命令或检查方法；
- 完成标准；
- 停止条件；
- 实际结果和证据位置。

使用计划时默认一次只执行一个步骤；低风险且已批准的批次可以使用批次执行模式。当前步骤未通过验证、存在环境阻塞或高风险步骤缺少用户确认时，不进入下一步。步骤完成后先更新 `records/progress.md`；架构、契约、运维或验收发生变化时先同步正式文档，再同步 memory-bank 摘要。

根据风险执行上下文预检：普通功能读取需求、架构、计划和进度；架构、数据库、公共契约、生产数据和发布变更读取完整相关文档及回滚资料。工具特定的 `/init`、`/clear`、`/new` 或 Ask/Plan 模式只作为客户端能力参考，不作为本流程的硬性命令。

## 文档同步判断

| 改动内容 | 至少检查 |
|---|---|
| 新功能 | requirements、architecture、plan、acceptance、CHANGELOG |
| API/数据结构 | contracts、architecture、tests、plan |
| 运行行为 | operations、acceptance、CHANGELOG |
| 技术选型 | ADR、tech-stack、architecture |
| 发布/部署 | operations、CHANGELOG、回滚记录 |

