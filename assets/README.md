# Skill 资源目录说明

`assets/` 用于存放 Skill 在生成结果时会复制、改写或引用的资源。

当前资源：

```text
assets/references/
assets/templates/
```

- `assets/references/` 是 AI 在特定工作模式下按需读取的纪律参考（方案澄清与领域建模、疑难 Bug 诊断、测试设计与双轴评审、架构设计与深化、会话交接与阶段复盘），不复制到项目，也不替代项目正式文档。
- `assets/templates/` 中的文件是项目文档模板，不是当前项目的实际文档。使用时应复制到目标项目的 `docs/` 或 `records/` 目录，并根据项目情况填写。

首次使用请先阅读 `assets/templates/README.md`。

`memory-bank/` 默认不启用；仅当正式文档天然庞大、需要独立 AI 摘要层时，再阅读：

```text
assets/templates/11_实施计划模板.md
assets/templates/12_记忆库使用说明.md
assets/templates/13_记忆库入口模板.md
```

这三个模板的用途见 `assets/templates/README.md` 的文件对应关系表。
